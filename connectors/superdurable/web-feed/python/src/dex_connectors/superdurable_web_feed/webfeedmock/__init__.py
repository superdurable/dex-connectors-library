# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Web Feeds mock API."""

from .._generated.mock import Mock as Mock
from .._generated.mock import discover_feeds_blog_home_page as discover_feeds_blog_home_page
from .._generated.mock import discover_feeds_defect as discover_feeds_defect
from .._generated.mock import discover_feeds_discovered as discover_feeds_discovered
from .._generated.mock import discover_feeds_forbidden as discover_feeds_forbidden
from .._generated.mock import discover_feeds_invalid_response as discover_feeds_invalid_response
from .._generated.mock import discover_feeds_missing as discover_feeds_missing
from .._generated.mock import discover_feeds_not_found as discover_feeds_not_found
from .._generated.mock import discover_feeds_private_address as discover_feeds_private_address
from .._generated.mock import discover_feeds_provider_rejected as discover_feeds_provider_rejected
from .._generated.mock import discover_feeds_retry as discover_feeds_retry
from .._generated.mock import discover_feeds_serves_pdf as discover_feeds_serves_pdf
from .._generated.mock import discover_feeds_unreachable as discover_feeds_unreachable
from .._generated.mock import read_feed_defect as read_feed_defect
from .._generated.mock import read_feed_engineering_blog as read_feed_engineering_blog
from .._generated.mock import read_feed_forbidden as read_feed_forbidden
from .._generated.mock import read_feed_host_missing as read_feed_host_missing
from .._generated.mock import read_feed_invalid_response as read_feed_invalid_response
from .._generated.mock import read_feed_not_found as read_feed_not_found
from .._generated.mock import read_feed_not_modified as read_feed_not_modified
from .._generated.mock import read_feed_provider_rejected as read_feed_provider_rejected
from .._generated.mock import read_feed_read as read_feed_read
from .._generated.mock import read_feed_removed as read_feed_removed
from .._generated.mock import read_feed_retry as read_feed_retry
from .._generated.mock import read_feed_serves_html as read_feed_serves_html
from .._generated.mock import read_feed_unchanged as read_feed_unchanged
from .._generated.mock import read_feed_unreachable as read_feed_unreachable
from .._generated.mock import read_page_blog_post_text as read_page_blog_post_text
from .._generated.mock import read_page_defect as read_page_defect
from .._generated.mock import read_page_forbidden as read_page_forbidden
from .._generated.mock import read_page_host_missing as read_page_host_missing
from .._generated.mock import read_page_invalid_response as read_page_invalid_response
from .._generated.mock import read_page_metadata_blog_post_page as read_page_metadata_blog_post_page
from .._generated.mock import read_page_metadata_defect as read_page_metadata_defect
from .._generated.mock import read_page_metadata_expired_certificate as read_page_metadata_expired_certificate
from .._generated.mock import read_page_metadata_forbidden as read_page_metadata_forbidden
from .._generated.mock import read_page_metadata_invalid_response as read_page_metadata_invalid_response
from .._generated.mock import read_page_metadata_not_found as read_page_metadata_not_found
from .._generated.mock import read_page_metadata_provider_rejected as read_page_metadata_provider_rejected
from .._generated.mock import read_page_metadata_read as read_page_metadata_read
from .._generated.mock import read_page_metadata_retry as read_page_metadata_retry
from .._generated.mock import read_page_metadata_serves_image as read_page_metadata_serves_image
from .._generated.mock import read_page_metadata_unpublished as read_page_metadata_unpublished
from .._generated.mock import read_page_metadata_unreachable as read_page_metadata_unreachable
from .._generated.mock import read_page_not_found as read_page_not_found
from .._generated.mock import read_page_not_modified as read_page_not_modified
from .._generated.mock import read_page_provider_rejected as read_page_provider_rejected
from .._generated.mock import read_page_read as read_page_read
from .._generated.mock import read_page_retry as read_page_retry
from .._generated.mock import read_page_serves_pdf as read_page_serves_pdf
from .._generated.mock import read_page_unchanged as read_page_unchanged
from .._generated.mock import read_page_unpublished as read_page_unpublished
from .._generated.mock import read_page_unreachable as read_page_unreachable
from .._generated.mock import read_sitemap_blog_posts as read_sitemap_blog_posts
from .._generated.mock import read_sitemap_defect as read_sitemap_defect
from .._generated.mock import read_sitemap_forbidden as read_sitemap_forbidden
from .._generated.mock import read_sitemap_host_missing as read_sitemap_host_missing
from .._generated.mock import read_sitemap_invalid_response as read_sitemap_invalid_response
from .._generated.mock import read_sitemap_missing as read_sitemap_missing
from .._generated.mock import read_sitemap_not_found as read_sitemap_not_found
from .._generated.mock import read_sitemap_not_modified as read_sitemap_not_modified
from .._generated.mock import read_sitemap_provider_rejected as read_sitemap_provider_rejected
from .._generated.mock import read_sitemap_read as read_sitemap_read
from .._generated.mock import read_sitemap_retry as read_sitemap_retry
from .._generated.mock import read_sitemap_serves_html as read_sitemap_serves_html
from .._generated.mock import read_sitemap_unchanged as read_sitemap_unchanged
from .._generated.mock import read_sitemap_unreachable as read_sitemap_unreachable

__all__ = [
    "Mock",
    "discover_feeds_blog_home_page",
    "discover_feeds_defect",
    "discover_feeds_discovered",
    "discover_feeds_forbidden",
    "discover_feeds_invalid_response",
    "discover_feeds_missing",
    "discover_feeds_not_found",
    "discover_feeds_private_address",
    "discover_feeds_provider_rejected",
    "discover_feeds_retry",
    "discover_feeds_serves_pdf",
    "discover_feeds_unreachable",
    "read_feed_defect",
    "read_feed_engineering_blog",
    "read_feed_forbidden",
    "read_feed_host_missing",
    "read_feed_invalid_response",
    "read_feed_not_found",
    "read_feed_not_modified",
    "read_feed_provider_rejected",
    "read_feed_read",
    "read_feed_removed",
    "read_feed_retry",
    "read_feed_serves_html",
    "read_feed_unchanged",
    "read_feed_unreachable",
    "read_page_blog_post_text",
    "read_page_defect",
    "read_page_forbidden",
    "read_page_host_missing",
    "read_page_invalid_response",
    "read_page_metadata_blog_post_page",
    "read_page_metadata_defect",
    "read_page_metadata_expired_certificate",
    "read_page_metadata_forbidden",
    "read_page_metadata_invalid_response",
    "read_page_metadata_not_found",
    "read_page_metadata_provider_rejected",
    "read_page_metadata_read",
    "read_page_metadata_retry",
    "read_page_metadata_serves_image",
    "read_page_metadata_unpublished",
    "read_page_metadata_unreachable",
    "read_page_not_found",
    "read_page_not_modified",
    "read_page_provider_rejected",
    "read_page_read",
    "read_page_retry",
    "read_page_serves_pdf",
    "read_page_unchanged",
    "read_page_unpublished",
    "read_page_unreachable",
    "read_sitemap_blog_posts",
    "read_sitemap_defect",
    "read_sitemap_forbidden",
    "read_sitemap_host_missing",
    "read_sitemap_invalid_response",
    "read_sitemap_missing",
    "read_sitemap_not_found",
    "read_sitemap_not_modified",
    "read_sitemap_provider_rejected",
    "read_sitemap_read",
    "read_sitemap_retry",
    "read_sitemap_serves_html",
    "read_sitemap_unchanged",
    "read_sitemap_unreachable",
]
