# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from dex_connectors.sdk import format_rfc3339_nano

from .timestamps import canonical_go_timestamp

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ReadFeedInput selects one feed document and, optionally, the validators of a previous read of it.
@dataclass(frozen=True, slots=True)
class ReadFeedInput:
    # URL is the absolute http or https URL of the feed document, such as https://go.dev/blog/feed.atom. An
    # http URL is requested over https at the same host; a fragment is ignored.
    url: str = ''
    # ETag is the etag a previous read of this feed returned. The connector sends it as If-None-Match.
    # Empty sends no If-None-Match header.
    etag: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LastModified is the lastModified a previous read of this feed returned, an HTTP date. The connector
    # sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
    last_modified: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True})
    # Limit bounds the returned items, from 1 through 200, in document order. Zero selects 50.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # MaxSummaryCharacters bounds each item summary in Unicode code points, from 1 through 4000. Zero
    # selects 500.
    max_summary_characters: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxSummaryCharacters', 'dex_json_omit_default': True})


setattr(ReadFeedInput, '__module__', 'dex_connectors.superdurable_web_feed.models')


# FeedItem is one RSS item, Atom entry, or JSON Feed item.
@dataclass(frozen=True, slots=True)
class FeedItem:
    # ID is the entry's stable identity: the RSS guid, Atom id, RDF rdf:about, or JSON Feed id; else its
    # link; else a sha256: digest of its title and dates. An identity longer than 2048 bytes is replaced by
    # its sha256: digest.
    id: str = ''
    # Title is the entry title as plain text, at most 500 code points.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Link is the absolute http or https URL of the entry's page, resolved against xml:base and the feed URL.
    link: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PublishedAt is the entry's publication time in UTC, when the feed states a readable one.
    published_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'publishedAt', 'dex_json_omit_default': True})
    # UpdatedAt is the entry's last update time in UTC, when the feed states a readable one.
    updated_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'updatedAt', 'dex_json_omit_default': True})
    # Summary is the entry summary, or its content when there is no summary, as plain text within the
    # requested bound. A cut summary ends with an ellipsis.
    summary: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Authors holds up to 20 author names, each at most 200 code points.
    authors: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # Categories holds up to 20 distinct categories or tags, each at most 200 code points.
    categories: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.published_at is not None:
            timestamp = self.published_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'published_at'))
            object.__setattr__(self, 'published_at', canonical)
        if self.updated_at is not None:
            timestamp = self.updated_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'updated_at'))
            object.__setattr__(self, 'updated_at', canonical)


setattr(FeedItem, '__module__', 'dex_connectors.superdurable_web_feed.models')


# Feed is one parsed feed document, or only the refreshed validators when the branch is notModified.
# Text fields are untrusted provider text with HTML removed; escape them before rendering as HTML.
@dataclass(frozen=True, slots=True)
class Feed:
    # Format is the syndication format of the document. It is empty for notModified.
    format: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Title is the feed title as plain text.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # SiteURL is the absolute URL of the site the feed belongs to, when the feed names one.
    site_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteUrl', 'dex_json_omit_default': True})
    # Description is the feed description or subtitle as plain text, at most 1000 code points.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # UpdatedAt is the feed-level update time in UTC: Atom updated, or RSS lastBuildDate or pubDate.
    updated_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'updatedAt', 'dex_json_omit_default': True})
    # FinalURL is the https URL that served the response after redirects. A poller may store it in place
    # of the requested URL.
    final_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'finalUrl'})
    # ETag is the response's ETag header. Pass it as the next read's etag. Empty when the site sent none.
    etag: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LastModified is the response's Last-Modified header. Pass it as the next read's lastModified. Empty
    # when the site sent none.
    last_modified: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True})
    # FetchedAt is the UTC time the Worker read the response.
    fetched_at: str = _dataclass_field(default='0001-01-01T00:00:00Z', metadata={'dex_json_name': 'fetchedAt'})
    # Items holds at most the requested limit of entries in document order, which is usually newest first.
    items: tuple[FeedItem, ...] = ()
    # ItemCount is the number of entries in the whole document.
    item_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'itemCount'})
    # HasMore reports that the document held more entries than Items.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})

    def __post_init__(self) -> None:
        if self.updated_at is not None:
            timestamp = self.updated_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'updated_at'))
            object.__setattr__(self, 'updated_at', canonical)
        if self.fetched_at is not None:
            timestamp = self.fetched_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'fetched_at'))
            object.__setattr__(self, 'fetched_at', canonical)
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


Feed.__annotations__['items'] = tuple[FeedItem, ...] | None
Feed.__dataclass_fields__['items'].type = tuple[FeedItem, ...] | None
setattr(Feed, '__module__', 'dex_connectors.superdurable_web_feed.models')


# DiscoverFeedsInput selects the HTML page whose advertised feeds are listed.
@dataclass(frozen=True, slots=True)
class DiscoverFeedsInput:
    # URL is the absolute http or https URL of an HTML page, usually a site's home page or blog index, such
    # as https://go.dev/blog/. An http URL is requested over https at the same host.
    url: str = ''


setattr(DiscoverFeedsInput, '__module__', 'dex_connectors.superdurable_web_feed.models')


# DiscoveredFeed is one link rel=alternate element that names a feed media type.
@dataclass(frozen=True, slots=True)
class DiscoveredFeed:
    # URL is the absolute feed URL without a fragment, resolved against the page's base element and final
    # URL. Read it with readFeed.
    url: str = ''
    # Title is the link element's title attribute, when present.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # MediaType is application/rss+xml, application/atom+xml, or application/feed+json.
    media_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'mediaType'})


setattr(DiscoveredFeed, '__module__', 'dex_connectors.superdurable_web_feed.models')


# DiscoveredFeeds lists the feeds one page advertises. Titles are untrusted provider text.
@dataclass(frozen=True, slots=True)
class DiscoveredFeeds:
    # FinalURL is the https URL that served the page after redirects.
    final_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'finalUrl'})
    # PageTitle is the page's title element as plain text.
    page_title: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageTitle', 'dex_json_omit_default': True})
    # Feeds holds up to 20 advertised feeds in page order without duplicates. Empty means the page
    # advertises none; a sitemap or a known feed path may still exist.
    feeds: tuple[DiscoveredFeed, ...] = ()
    # IsTruncated reports that the page was longer than maxPageBytes and only its prefix was searched.
    is_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isTruncated'})
    # FetchedAt is the UTC time the Worker read the page.
    fetched_at: str = _dataclass_field(default='0001-01-01T00:00:00Z', metadata={'dex_json_name': 'fetchedAt'})

    def __post_init__(self) -> None:
        if self.fetched_at is not None:
            timestamp = self.fetched_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'fetched_at'))
            object.__setattr__(self, 'fetched_at', canonical)
        object.__setattr__(self, 'feeds', _replace_nil_slices(self.feeds, 1))


DiscoveredFeeds.__annotations__['feeds'] = tuple[DiscoveredFeed, ...] | None
DiscoveredFeeds.__dataclass_fields__['feeds'].type = tuple[DiscoveredFeed, ...] | None
setattr(DiscoveredFeeds, '__module__', 'dex_connectors.superdurable_web_feed.models')


# ReadSitemapInput selects one sitemap, the entries to keep, and optionally the validators of a previous read.
@dataclass(frozen=True, slots=True)
class ReadSitemapInput:
    # URL is the absolute http or https URL of the sitemap, such as https://www.example.com/sitemap.xml or a
    # .xml.gz file. An http URL is requested over https at the same host.
    url: str = ''
    # PathPrefix keeps only urlset entries whose URL path starts with it, compared case-sensitively, such as
    # /blog/. It must start with a slash. Empty keeps every path. It does not filter a sitemap index.
    path_prefix: str = _dataclass_field(default='', metadata={'dex_json_name': 'pathPrefix', 'dex_json_omit_default': True})
    # LastModifiedAfter keeps only urlset entries whose lastmod, or Google News publication date when lastmod
    # is missing, is strictly after it. Entries with neither never match. Nil keeps entries of any date. It
    # does not filter a sitemap index.
    last_modified_after: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastModifiedAfter', 'dex_json_omit_default': True})
    # Limit bounds the returned entries or child sitemaps, from 1 through 2000. Zero selects 200.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # ETag is the etag a previous read of this sitemap returned. The connector sends it as If-None-Match.
    # Empty sends no If-None-Match header.
    etag: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LastModified is the lastModified a previous read of this sitemap returned, an HTTP date. The connector
    # sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
    last_modified: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.last_modified_after is not None:
            timestamp = self.last_modified_after
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'last_modified_after'))
            object.__setattr__(self, 'last_modified_after', canonical)


setattr(ReadSitemapInput, '__module__', 'dex_connectors.superdurable_web_feed.models')


# SitemapEntry is one url element of a urlset.
@dataclass(frozen=True, slots=True)
class SitemapEntry:
    # URL is the absolute http or https page URL from loc.
    url: str = ''
    # LastModifiedAt is the entry's lastmod in UTC, when present and readable.
    last_modified_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastModifiedAt', 'dex_json_omit_default': True})
    # NewsTitle is the Google News sitemap title of the article, when present.
    news_title: str = _dataclass_field(default='', metadata={'dex_json_name': 'newsTitle', 'dex_json_omit_default': True})
    # NewsPublishedAt is the Google News sitemap publication date in UTC, when present and readable.
    news_published_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'newsPublishedAt', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.last_modified_at is not None:
            timestamp = self.last_modified_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'last_modified_at'))
            object.__setattr__(self, 'last_modified_at', canonical)
        if self.news_published_at is not None:
            timestamp = self.news_published_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'news_published_at'))
            object.__setattr__(self, 'news_published_at', canonical)


setattr(SitemapEntry, '__module__', 'dex_connectors.superdurable_web_feed.models')


# ChildSitemap is one sitemap element of a sitemap index.
@dataclass(frozen=True, slots=True)
class ChildSitemap:
    # URL is the absolute http or https URL of the child sitemap from loc.
    url: str = ''
    # LastModifiedAt is the child's lastmod in UTC, when present and readable.
    last_modified_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastModifiedAt', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.last_modified_at is not None:
            timestamp = self.last_modified_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'last_modified_at'))
            object.__setattr__(self, 'last_modified_at', canonical)


setattr(ChildSitemap, '__module__', 'dex_connectors.superdurable_web_feed.models')


# Sitemap is one parsed sitemap, or only the refreshed validators when the branch is notModified.
@dataclass(frozen=True, slots=True)
class Sitemap:
    # Kind is urlset or sitemapIndex. It is empty for notModified.
    kind: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # FinalURL is the https URL that served the sitemap after redirects.
    final_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'finalUrl'})
    # Entries holds, for a urlset, the matching page entries newest first: entries with a date by that date
    # descending, then undated entries in document order. It is empty for an index.
    entries: tuple[SitemapEntry, ...] = ()
    # Sitemaps holds, for an index, its child sitemaps ordered the same way. Read each with readSitemap. It
    # is empty for a urlset.
    sitemaps: tuple[ChildSitemap, ...] = ()
    # TotalEntryCount is the number of url or sitemap entries with a usable URL in the whole document.
    total_entry_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalEntryCount'})
    # MatchedEntryCount is the number of entries that pass pathPrefix and lastModifiedAfter; for an index it
    # equals TotalEntryCount.
    matched_entry_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'matchedEntryCount'})
    # HasMore reports that more entries matched than the limit returned; the newest are kept.
    has_more: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasMore'})
    # ETag is the response's ETag header. Pass it as the next read's etag. Empty when the site sent none.
    etag: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LastModified is the response's Last-Modified header. Pass it as the next read's lastModified. Empty
    # when the site sent none.
    last_modified: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True})
    # FetchedAt is the UTC time the Worker read the response.
    fetched_at: str = _dataclass_field(default='0001-01-01T00:00:00Z', metadata={'dex_json_name': 'fetchedAt'})

    def __post_init__(self) -> None:
        if self.fetched_at is not None:
            timestamp = self.fetched_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'fetched_at'))
            object.__setattr__(self, 'fetched_at', canonical)
        object.__setattr__(self, 'entries', _replace_nil_slices(self.entries, 1))
        object.__setattr__(self, 'sitemaps', _replace_nil_slices(self.sitemaps, 1))


Sitemap.__annotations__['entries'] = tuple[SitemapEntry, ...] | None
Sitemap.__dataclass_fields__['entries'].type = tuple[SitemapEntry, ...] | None
Sitemap.__annotations__['sitemaps'] = tuple[ChildSitemap, ...] | None
Sitemap.__dataclass_fields__['sitemaps'].type = tuple[ChildSitemap, ...] | None
setattr(Sitemap, '__module__', 'dex_connectors.superdurable_web_feed.models')


# ReadPageMetadataInput selects the article page whose head metadata is read.
@dataclass(frozen=True, slots=True)
class ReadPageMetadataInput:
    # URL is the absolute http or https URL of one HTML page, such as a post URL from readSitemap. An http
    # URL is requested over https at the same host.
    url: str = ''


setattr(ReadPageMetadataInput, '__module__', 'dex_connectors.superdurable_web_feed.models')


# OpenGraphMetadata holds the Open Graph properties of one page.
@dataclass(frozen=True, slots=True)
class OpenGraphMetadata:
    # Title is og:title.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Description is og:description.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ImageURL is the absolute og:image URL, or og:image:secure_url or og:image:url when og:image is missing.
    image_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'imageUrl', 'dex_json_omit_default': True})
    # Type is og:type, such as article or website.
    type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # SiteName is og:site_name.
    site_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteName', 'dex_json_omit_default': True})


setattr(OpenGraphMetadata, '__module__', 'dex_connectors.superdurable_web_feed.models')


# StructuredDataMetadata holds the fields of one JSON-LD node.
@dataclass(frozen=True, slots=True)
class StructuredDataMetadata:
    # Type is the node's first @type, such as BlogPosting.
    type: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Headline is the node's headline, or its name when it has no headline.
    headline: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # DatePublished is the node's datePublished in UTC.
    date_published: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'datePublished', 'dex_json_omit_default': True})
    # DateModified is the node's dateModified in UTC.
    date_modified: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'dateModified', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        if self.date_published is not None:
            timestamp = self.date_published
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'date_published'))
            object.__setattr__(self, 'date_published', canonical)
        if self.date_modified is not None:
            timestamp = self.date_modified
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'date_modified'))
            object.__setattr__(self, 'date_modified', canonical)


setattr(StructuredDataMetadata, '__module__', 'dex_connectors.superdurable_web_feed.models')


# PageMetadata is the head metadata of one page. Every field the page does not declare is empty, and
# text fields are untrusted provider text with HTML removed.
@dataclass(frozen=True, slots=True)
class PageMetadata:
    # FinalURL is the https URL that served the page after redirects.
    final_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'finalUrl'})
    # Title is the page's title element as plain text, at most 500 code points.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Description is the meta name=description content, at most 1000 code points.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # CanonicalURL is the absolute link rel=canonical URL.
    canonical_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'canonicalUrl', 'dex_json_omit_default': True})
    # OpenGraph holds the page's og: properties.
    open_graph: OpenGraphMetadata = _dataclass_field(default_factory=OpenGraphMetadata, metadata={'dex_json_name': 'openGraph'})
    # ArticlePublishedAt is the article:published_time property in UTC.
    article_published_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'articlePublishedAt', 'dex_json_omit_default': True})
    # ArticleModifiedAt is the article:modified_time property in UTC.
    article_modified_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'articleModifiedAt', 'dex_json_omit_default': True})
    # StructuredData holds the headline and dates of the page's first JSON-LD article, or of its first
    # JSON-LD node with a headline or date when it declares no article type.
    structured_data: StructuredDataMetadata = _dataclass_field(default_factory=StructuredDataMetadata, metadata={'dex_json_name': 'structuredData'})
    # PublishedAt is the best publication time: ArticlePublishedAt, else StructuredData.DatePublished.
    published_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'publishedAt', 'dex_json_omit_default': True})
    # ModifiedAt is the best modification time: ArticleModifiedAt, else StructuredData.DateModified, else
    # the og:updated_time property.
    modified_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'modifiedAt', 'dex_json_omit_default': True})
    # IsTruncated reports that the page was longer than maxPageBytes and only its prefix was read.
    is_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isTruncated'})
    # FetchedAt is the UTC time the Worker read the page.
    fetched_at: str = _dataclass_field(default='0001-01-01T00:00:00Z', metadata={'dex_json_name': 'fetchedAt'})

    def __post_init__(self) -> None:
        if self.article_published_at is not None:
            timestamp = self.article_published_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'article_published_at'))
            object.__setattr__(self, 'article_published_at', canonical)
        if self.article_modified_at is not None:
            timestamp = self.article_modified_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'article_modified_at'))
            object.__setattr__(self, 'article_modified_at', canonical)
        if self.published_at is not None:
            timestamp = self.published_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'published_at'))
            object.__setattr__(self, 'published_at', canonical)
        if self.modified_at is not None:
            timestamp = self.modified_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'modified_at'))
            object.__setattr__(self, 'modified_at', canonical)
        if self.fetched_at is not None:
            timestamp = self.fetched_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'fetched_at'))
            object.__setattr__(self, 'fetched_at', canonical)


setattr(PageMetadata, '__module__', 'dex_connectors.superdurable_web_feed.models')


# ReadPageInput selects one article page and, optionally, the validators of a previous read of it.
@dataclass(frozen=True, slots=True)
class ReadPageInput:
    # URL is the absolute http or https URL of one article or blog post page, such as a post URL from
    # readFeed or readSitemap. An http URL is requested over https at the same host; a fragment is ignored.
    url: str = ''
    # ETag is the etag a previous read of this page returned. The connector sends it as If-None-Match.
    # Empty sends no If-None-Match header.
    etag: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LastModified is the lastModified a previous read of this page returned, an HTTP date. The connector
    # sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
    last_modified: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True})
    # MaxTextCharacters bounds Text in Unicode code points, from 1 through 100000. Zero selects 20000.
    max_text_characters: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxTextCharacters', 'dex_json_omit_default': True})


setattr(ReadPageInput, '__module__', 'dex_connectors.superdurable_web_feed.models')


# Page is the readable text and head metadata of one page, or only the refreshed validators when the
# branch is notModified. Text fields are untrusted provider text with HTML removed; escape them before
# rendering as HTML.
@dataclass(frozen=True, slots=True)
class Page:
    # FinalURL is the https URL that served the page after redirects.
    final_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'finalUrl'})
    # StatusCode is the HTTP status of the final response: a 2xx status, or 304 for notModified.
    status_code: int = _dataclass_field(default=0, metadata={'dex_json_name': 'statusCode'})
    # ContentType is the media type the page was read as: text/html, application/xhtml+xml, or text/plain.
    # A response without a Content-Type header is read as text/html. It is empty for notModified.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType', 'dex_json_omit_default': True})
    # Title is the page's title element as plain text, else its og:title, at most 500 code points.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Description is the meta name=description content, else og:description, at most 1000 code points.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # SiteName is the og:site_name property, at most 200 code points.
    site_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'siteName', 'dex_json_omit_default': True})
    # CanonicalURL is the absolute link rel=canonical URL.
    canonical_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'canonicalUrl', 'dex_json_omit_default': True})
    # PublishedAt is the article:published_time property in UTC, else the JSON-LD article datePublished.
    published_at: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'publishedAt', 'dex_json_omit_default': True})
    # Text is the page's readable text with paragraphs separated by one blank line and a line break inside
    # a paragraph kept as one newline. HTML text comes from the article element with the most text, else
    # the main element with the most text, else the whole page, without script, style, noscript, template,
    # svg, math, iframe, title, nav, header, footer, aside, button, select, and textarea content; other
    # whitespace runs collapse to one space. A plain-text page is returned with only its surrounding
    # whitespace trimmed. Text is cut to maxTextCharacters, preferring a word boundary, and a cut text ends
    # with an ellipsis that counts toward the bound.
    text: str = ''
    # IsTextTruncated reports that Text was cut to maxTextCharacters.
    is_text_truncated: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isTextTruncated'})
    # ETag is the response's ETag header. Pass it as the next read's etag. Empty when the site sent none.
    etag: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # LastModified is the response's Last-Modified header. Pass it as the next read's lastModified. Empty
    # when the site sent none.
    last_modified: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastModified', 'dex_json_omit_default': True})
    # FetchedAt is the UTC time the Worker read the page.
    fetched_at: str = _dataclass_field(default='0001-01-01T00:00:00Z', metadata={'dex_json_name': 'fetchedAt'})

    def __post_init__(self) -> None:
        if self.published_at is not None:
            timestamp = self.published_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'published_at'))
            object.__setattr__(self, 'published_at', canonical)
        if self.fetched_at is not None:
            timestamp = self.fetched_at
            canonical = (format_rfc3339_nano(timestamp) if isinstance(timestamp, datetime) else canonical_go_timestamp(timestamp, 'fetched_at'))
            object.__setattr__(self, 'fetched_at', canonical)


setattr(Page, '__module__', 'dex_connectors.superdurable_web_feed.models')
