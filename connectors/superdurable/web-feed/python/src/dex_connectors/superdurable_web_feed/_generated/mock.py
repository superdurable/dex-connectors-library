# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ChildSitemap, DiscoverFeedsInput, DiscoveredFeed, DiscoveredFeeds, Feed, FeedItem, OpenGraphMetadata, Page, PageMetadata, ReadFeedInput, ReadPageInput, ReadPageMetadataInput, ReadSitemapInput, Sitemap, SitemapEntry, StructuredDataMetadata
from .definitions import CONNECTOR_ID, DEFECT, DISCOVERED, DISCOVER_FEEDS_DEFINITION, INVALID_RESPONSE, NOT_FOUND, NOT_MODIFIED, PROVIDER_REJECTED, READ, READ_FEED_DEFINITION, READ_PAGE_DEFINITION, READ_PAGE_METADATA_DEFINITION, READ_SITEMAP_DEFINITION, UNREACHABLE

def read_feed_read(value: Feed, failure: Failure | None = None) -> Case[Feed]:
    return Case.branch_result(READ, value, failure)

setattr(read_feed_read, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_not_modified(value: Feed, failure: Failure | None = None) -> Case[Feed]:
    return Case.branch_result(NOT_MODIFIED, value, failure)

setattr(read_feed_not_modified, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_not_found(value: Feed, failure: Failure | None = None) -> Case[Feed]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(read_feed_not_found, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_provider_rejected(value: Feed, failure: Failure | None = None) -> Case[Feed]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(read_feed_provider_rejected, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_unreachable(value: Feed, failure: Failure | None = None) -> Case[Feed]:
    return Case.branch_result(UNREACHABLE, value, failure)

setattr(read_feed_unreachable, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_invalid_response(value: Feed, failure: Failure | None = None) -> Case[Feed]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(read_feed_invalid_response, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_defect(value: Feed, failure: Failure | None = None) -> Case[Feed]:
    return Case.branch_result(DEFECT, value, failure)

setattr(read_feed_defect, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_retry(failure: Failure, after_seconds: float = 0) -> Case[Feed]:
    return Case.retry(failure, after_seconds)

setattr(read_feed_retry, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_engineering_blog() -> Case[Feed]:
    return Case.branch_result(READ, Feed(format='atom', title='Example Engineering Blog', site_url='https://blog.example.com/', description='Notes from the example engineering team.', updated_at='2026-11-10T09:30:00Z', final_url='https://blog.example.com/feed.xml', etag='"6f1e-5c2a"', last_modified='Tue, 10 Nov 2026 09:30:00 GMT', fetched_at='2026-11-10T10:00:00Z', items=(FeedItem(id='tag:blog.example.com,2026:post-42', title='Faster builds with a shared cache', link='https://blog.example.com/posts/faster-builds', published_at='2026-11-10T09:30:00Z', updated_at='2026-11-10T09:30:00Z', summary='How the team cut clean build times in half by sharing one remote cache.', authors=('Avery Chen',), categories=('builds', 'tooling')), FeedItem(id='tag:blog.example.com,2026:post-41', title='Notes from the release retrospective', link='https://blog.example.com/posts/release-retrospective', published_at='2026-11-03T15:00:00Z', summary='What went well in the last release and what the team will change next time.', authors=('Jordan Lee',), categories=('process',))), item_count=2, has_more=False))

setattr(read_feed_engineering_blog, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_unchanged() -> Case[Feed]:
    return Case.branch_result(NOT_MODIFIED, Feed(final_url='https://blog.example.com/feed.xml', etag='"6f1e-5c2a"', last_modified='Tue, 10 Nov 2026 09:30:00 GMT', fetched_at='2026-11-10T11:00:00Z', items=(), item_count=0, has_more=False))

setattr(read_feed_unchanged, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_removed() -> Case[Feed]:
    return Case.branch_result(NOT_FOUND, Feed(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "readFeed", "The site answered 410 Gone for the feed URL."))

setattr(read_feed_removed, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_forbidden() -> Case[Feed]:
    return Case.branch_result(PROVIDER_REJECTED, Feed(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "readFeed", "The site refused the feed request with HTTP 403."))

setattr(read_feed_forbidden, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_host_missing() -> Case[Feed]:
    return Case.branch_result(UNREACHABLE, Feed(), Failure(FailureKind.TRANSPORT, CONNECTOR_ID, "readFeed", "The feed host does not exist."))

setattr(read_feed_host_missing, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_feed_serves_html() -> Case[Feed]:
    return Case.branch_result(INVALID_RESPONSE, Feed(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "readFeed", "The URL serves an HTML page, not a feed; find its feeds with discoverFeeds."))

setattr(read_feed_serves_html, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_discovered(value: DiscoveredFeeds, failure: Failure | None = None) -> Case[DiscoveredFeeds]:
    return Case.branch_result(DISCOVERED, value, failure)

setattr(discover_feeds_discovered, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_not_found(value: DiscoveredFeeds, failure: Failure | None = None) -> Case[DiscoveredFeeds]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(discover_feeds_not_found, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_provider_rejected(value: DiscoveredFeeds, failure: Failure | None = None) -> Case[DiscoveredFeeds]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(discover_feeds_provider_rejected, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_unreachable(value: DiscoveredFeeds, failure: Failure | None = None) -> Case[DiscoveredFeeds]:
    return Case.branch_result(UNREACHABLE, value, failure)

setattr(discover_feeds_unreachable, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_invalid_response(value: DiscoveredFeeds, failure: Failure | None = None) -> Case[DiscoveredFeeds]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(discover_feeds_invalid_response, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_defect(value: DiscoveredFeeds, failure: Failure | None = None) -> Case[DiscoveredFeeds]:
    return Case.branch_result(DEFECT, value, failure)

setattr(discover_feeds_defect, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_retry(failure: Failure, after_seconds: float = 0) -> Case[DiscoveredFeeds]:
    return Case.retry(failure, after_seconds)

setattr(discover_feeds_retry, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_blog_home_page() -> Case[DiscoveredFeeds]:
    return Case.branch_result(DISCOVERED, DiscoveredFeeds(final_url='https://blog.example.com/', page_title='Example Engineering Blog', feeds=(DiscoveredFeed(url='https://blog.example.com/feed.xml', title='Example Engineering Blog', media_type='application/atom+xml'), DiscoveredFeed(url='https://blog.example.com/feed.json', title='Example Engineering Blog (JSON)', media_type='application/feed+json')), is_truncated=False, fetched_at='2026-11-10T10:00:00Z'))

setattr(discover_feeds_blog_home_page, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_missing() -> Case[DiscoveredFeeds]:
    return Case.branch_result(NOT_FOUND, DiscoveredFeeds(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "discoverFeeds", "The site answered 404 Not Found for the page URL."))

setattr(discover_feeds_missing, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_forbidden() -> Case[DiscoveredFeeds]:
    return Case.branch_result(PROVIDER_REJECTED, DiscoveredFeeds(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "discoverFeeds", "The site refused the page request with HTTP 403."))

setattr(discover_feeds_forbidden, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_private_address() -> Case[DiscoveredFeeds]:
    return Case.branch_result(UNREACHABLE, DiscoveredFeeds(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, "discoverFeeds", "The URL resolves to an address the connector will not connect to: only public addresses are allowed."))

setattr(discover_feeds_private_address, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def discover_feeds_serves_pdf() -> Case[DiscoveredFeeds]:
    return Case.branch_result(INVALID_RESPONSE, DiscoveredFeeds(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "discoverFeeds", "The URL serves application/pdf, not an HTML page."))

setattr(discover_feeds_serves_pdf, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_read(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(READ, value, failure)

setattr(read_sitemap_read, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_not_modified(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(NOT_MODIFIED, value, failure)

setattr(read_sitemap_not_modified, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_not_found(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(read_sitemap_not_found, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_provider_rejected(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(read_sitemap_provider_rejected, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_unreachable(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(UNREACHABLE, value, failure)

setattr(read_sitemap_unreachable, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_invalid_response(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(read_sitemap_invalid_response, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_defect(value: Sitemap, failure: Failure | None = None) -> Case[Sitemap]:
    return Case.branch_result(DEFECT, value, failure)

setattr(read_sitemap_defect, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_retry(failure: Failure, after_seconds: float = 0) -> Case[Sitemap]:
    return Case.retry(failure, after_seconds)

setattr(read_sitemap_retry, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_blog_posts() -> Case[Sitemap]:
    return Case.branch_result(READ, Sitemap(kind='urlset', final_url='https://www.example.com/sitemap.xml', entries=(SitemapEntry(url='https://www.example.com/blog/spring-release-notes', last_modified_at='2026-11-09T18:00:00Z'), SitemapEntry(url='https://www.example.com/blog/designing-for-retries', last_modified_at='2026-11-02T08:15:00Z')), sitemaps=(), total_entry_count=41, matched_entry_count=2, has_more=False, etag='W/"a41-17f"', fetched_at='2026-11-10T10:00:00Z'))

setattr(read_sitemap_blog_posts, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_unchanged() -> Case[Sitemap]:
    return Case.branch_result(NOT_MODIFIED, Sitemap(final_url='https://www.example.com/sitemap.xml', entries=(), sitemaps=(), total_entry_count=0, matched_entry_count=0, has_more=False, etag='W/"a41-17f"', fetched_at='2026-11-10T11:00:00Z'))

setattr(read_sitemap_unchanged, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_missing() -> Case[Sitemap]:
    return Case.branch_result(NOT_FOUND, Sitemap(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "readSitemap", "The site answered 404 Not Found for the sitemap URL."))

setattr(read_sitemap_missing, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_forbidden() -> Case[Sitemap]:
    return Case.branch_result(PROVIDER_REJECTED, Sitemap(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "readSitemap", "The site refused the sitemap request with HTTP 403."))

setattr(read_sitemap_forbidden, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_host_missing() -> Case[Sitemap]:
    return Case.branch_result(UNREACHABLE, Sitemap(), Failure(FailureKind.TRANSPORT, CONNECTOR_ID, "readSitemap", "The sitemap host does not exist."))

setattr(read_sitemap_host_missing, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_sitemap_serves_html() -> Case[Sitemap]:
    return Case.branch_result(INVALID_RESPONSE, Sitemap(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "readSitemap", "The URL serves text/html, not a sitemap."))

setattr(read_sitemap_serves_html, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_read(value: PageMetadata, failure: Failure | None = None) -> Case[PageMetadata]:
    return Case.branch_result(READ, value, failure)

setattr(read_page_metadata_read, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_not_found(value: PageMetadata, failure: Failure | None = None) -> Case[PageMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(read_page_metadata_not_found, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_provider_rejected(value: PageMetadata, failure: Failure | None = None) -> Case[PageMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(read_page_metadata_provider_rejected, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_unreachable(value: PageMetadata, failure: Failure | None = None) -> Case[PageMetadata]:
    return Case.branch_result(UNREACHABLE, value, failure)

setattr(read_page_metadata_unreachable, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_invalid_response(value: PageMetadata, failure: Failure | None = None) -> Case[PageMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(read_page_metadata_invalid_response, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_defect(value: PageMetadata, failure: Failure | None = None) -> Case[PageMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(read_page_metadata_defect, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_retry(failure: Failure, after_seconds: float = 0) -> Case[PageMetadata]:
    return Case.retry(failure, after_seconds)

setattr(read_page_metadata_retry, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_blog_post_page() -> Case[PageMetadata]:
    return Case.branch_result(READ, PageMetadata(final_url='https://www.example.com/blog/spring-release-notes', title='Spring release notes | Example', description='Everything the team released this spring, in one place.', canonical_url='https://www.example.com/blog/spring-release-notes', open_graph=OpenGraphMetadata(title='Spring release notes', description='Everything the team released this spring.', image_url='https://www.example.com/images/spring-release.png', type='article', site_name='Example'), article_published_at='2026-11-09T17:00:00Z', article_modified_at='2026-11-09T18:00:00Z', structured_data=StructuredDataMetadata(type='BlogPosting', headline='Spring release notes', date_published='2026-11-09T17:00:00Z', date_modified='2026-11-09T18:00:00Z'), published_at='2026-11-09T17:00:00Z', modified_at='2026-11-09T18:00:00Z', is_truncated=False, fetched_at='2026-11-10T10:00:00Z'))

setattr(read_page_metadata_blog_post_page, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_unpublished() -> Case[PageMetadata]:
    return Case.branch_result(NOT_FOUND, PageMetadata(open_graph=OpenGraphMetadata(), structured_data=StructuredDataMetadata()), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "readPageMetadata", "The site answered 404 Not Found for the page URL."))

setattr(read_page_metadata_unpublished, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_forbidden() -> Case[PageMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, PageMetadata(open_graph=OpenGraphMetadata(), structured_data=StructuredDataMetadata()), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "readPageMetadata", "The site refused the page request with HTTP 403."))

setattr(read_page_metadata_forbidden, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_expired_certificate() -> Case[PageMetadata]:
    return Case.branch_result(UNREACHABLE, PageMetadata(open_graph=OpenGraphMetadata(), structured_data=StructuredDataMetadata()), Failure(FailureKind.TRANSPORT, CONNECTOR_ID, "readPageMetadata", "The site's TLS certificate failed verification."))

setattr(read_page_metadata_expired_certificate, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_metadata_serves_image() -> Case[PageMetadata]:
    return Case.branch_result(INVALID_RESPONSE, PageMetadata(open_graph=OpenGraphMetadata(), structured_data=StructuredDataMetadata()), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "readPageMetadata", "The URL serves image/png, not an HTML page."))

setattr(read_page_metadata_serves_image, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_read(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(READ, value, failure)

setattr(read_page_read, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_not_modified(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(NOT_MODIFIED, value, failure)

setattr(read_page_not_modified, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_not_found(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(read_page_not_found, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_provider_rejected(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(read_page_provider_rejected, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_unreachable(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(UNREACHABLE, value, failure)

setattr(read_page_unreachable, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_invalid_response(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(read_page_invalid_response, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_defect(value: Page, failure: Failure | None = None) -> Case[Page]:
    return Case.branch_result(DEFECT, value, failure)

setattr(read_page_defect, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_retry(failure: Failure, after_seconds: float = 0) -> Case[Page]:
    return Case.retry(failure, after_seconds)

setattr(read_page_retry, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_blog_post_text() -> Case[Page]:
    return Case.branch_result(READ, Page(final_url='https://www.example.com/blog/spring-release-notes', status_code=200, content_type='text/html', title='Spring release notes | Example', description='Everything the team released this spring, in one place.', site_name='Example', canonical_url='https://www.example.com/blog/spring-release-notes', published_at='2026-11-09T17:00:00Z', text='Spring release notes\n\nThis spring the team released faster builds, a new dashboard, and clearer error messages.\n\nBuilds now share one remote cache, so a clean build takes half as long.\n\nThe dashboard shows every run on one page, with filters for status and owner.', is_text_truncated=False, etag='"3b-9f2c"', last_modified='Mon, 09 Nov 2026 18:00:00 GMT', fetched_at='2026-11-10T10:00:00Z'))

setattr(read_page_blog_post_text, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_unchanged() -> Case[Page]:
    return Case.branch_result(NOT_MODIFIED, Page(final_url='https://www.example.com/blog/spring-release-notes', status_code=304, text='', is_text_truncated=False, etag='"3b-9f2c"', last_modified='Mon, 09 Nov 2026 18:00:00 GMT', fetched_at='2026-11-10T11:00:00Z'))

setattr(read_page_unchanged, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_unpublished() -> Case[Page]:
    return Case.branch_result(NOT_FOUND, Page(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "readPage", "The site answered 404 Not Found for the page URL."))

setattr(read_page_unpublished, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_forbidden() -> Case[Page]:
    return Case.branch_result(PROVIDER_REJECTED, Page(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "readPage", "The site refused the page request with HTTP 403."))

setattr(read_page_forbidden, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_host_missing() -> Case[Page]:
    return Case.branch_result(UNREACHABLE, Page(), Failure(FailureKind.TRANSPORT, CONNECTOR_ID, "readPage", "The page host does not exist."))

setattr(read_page_host_missing, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

def read_page_serves_pdf() -> Case[Page]:
    return Case.branch_result(INVALID_RESPONSE, Page(), Failure(FailureKind.PROTOCOL, CONNECTOR_ID, "readPage", "The URL serves application/pdf, not an HTML or plain-text page."))

setattr(read_page_serves_pdf, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")


class Mock:

    def __init__(self, connection_name: str = "web-feed") -> None:
        self.read_feed_script: Query[ReadFeedInput, Feed] = Query(READ_FEED_DEFINITION)
        self.read_feed_script.default(read_feed_engineering_blog())
        self.discover_feeds_script: Query[DiscoverFeedsInput, DiscoveredFeeds] = Query(DISCOVER_FEEDS_DEFINITION)
        self.discover_feeds_script.default(discover_feeds_blog_home_page())
        self.read_sitemap_script: Query[ReadSitemapInput, Sitemap] = Query(READ_SITEMAP_DEFINITION)
        self.read_sitemap_script.default(read_sitemap_blog_posts())
        self.read_page_metadata_script: Query[ReadPageMetadataInput, PageMetadata] = Query(READ_PAGE_METADATA_DEFINITION)
        self.read_page_metadata_script.default(read_page_metadata_blog_post_page())
        self.read_page_script: Query[ReadPageInput, Page] = Query(READ_PAGE_DEFINITION)
        self.read_page_script.default(read_page_blog_post_text())
        self._connection = new_connection_with_operations(
            read_feed=self.read_feed_script,
            discover_feeds=self.discover_feeds_script,
            read_sitemap=self.read_sitemap_script,
            read_page_metadata=self.read_page_metadata_script,
            read_page=self.read_page_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.superdurable_web_feed.webfeedmock")

__all__ = [
    "Mock",
    "read_feed_read",
    "read_feed_not_modified",
    "read_feed_not_found",
    "read_feed_provider_rejected",
    "read_feed_unreachable",
    "read_feed_invalid_response",
    "read_feed_defect",
    "read_feed_retry",
    "read_feed_engineering_blog",
    "read_feed_unchanged",
    "read_feed_removed",
    "read_feed_forbidden",
    "read_feed_host_missing",
    "read_feed_serves_html",
    "discover_feeds_discovered",
    "discover_feeds_not_found",
    "discover_feeds_provider_rejected",
    "discover_feeds_unreachable",
    "discover_feeds_invalid_response",
    "discover_feeds_defect",
    "discover_feeds_retry",
    "discover_feeds_blog_home_page",
    "discover_feeds_missing",
    "discover_feeds_forbidden",
    "discover_feeds_private_address",
    "discover_feeds_serves_pdf",
    "read_sitemap_read",
    "read_sitemap_not_modified",
    "read_sitemap_not_found",
    "read_sitemap_provider_rejected",
    "read_sitemap_unreachable",
    "read_sitemap_invalid_response",
    "read_sitemap_defect",
    "read_sitemap_retry",
    "read_sitemap_blog_posts",
    "read_sitemap_unchanged",
    "read_sitemap_missing",
    "read_sitemap_forbidden",
    "read_sitemap_host_missing",
    "read_sitemap_serves_html",
    "read_page_metadata_read",
    "read_page_metadata_not_found",
    "read_page_metadata_provider_rejected",
    "read_page_metadata_unreachable",
    "read_page_metadata_invalid_response",
    "read_page_metadata_defect",
    "read_page_metadata_retry",
    "read_page_metadata_blog_post_page",
    "read_page_metadata_unpublished",
    "read_page_metadata_forbidden",
    "read_page_metadata_expired_certificate",
    "read_page_metadata_serves_image",
    "read_page_read",
    "read_page_not_modified",
    "read_page_not_found",
    "read_page_provider_rejected",
    "read_page_unreachable",
    "read_page_invalid_response",
    "read_page_defect",
    "read_page_retry",
    "read_page_blog_post_text",
    "read_page_unchanged",
    "read_page_unpublished",
    "read_page_forbidden",
    "read_page_host_missing",
    "read_page_serves_pdf",
]
