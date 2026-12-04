# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "web-feed"
PROVIDER = "web-feed"
READ_FEED_OPERATION_ID = "readFeed"
DISCOVER_FEEDS_OPERATION_ID = "discoverFeeds"
READ_SITEMAP_OPERATION_ID = "readSitemap"
READ_PAGE_METADATA_OPERATION_ID = "readPageMetadata"
READ_PAGE_OPERATION_ID = "readPage"
DEFECT = "defect"
DISCOVERED = "discovered"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
NOT_MODIFIED = "notModified"
PROVIDER_REJECTED = "providerRejected"
READ = "read"
UNREACHABLE = "unreachable"

READ_FEED_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, READ_FEED_OPERATION_ID),
    (
        BranchDefinition(READ, "The feed was downloaded and parsed; the result holds its items and the validators for the next conditional GET.", False),
        BranchDefinition(NOT_MODIFIED, "The site answered 304 Not Modified to the conditional GET; the result holds only the refreshed validators and no items.", True),
        BranchDefinition(NOT_FOUND, "The site answered 404 Not Found or 410 Gone for the feed URL or its redirect target.", True),
        BranchDefinition(PROVIDER_REJECTED, "The site refused the request with another 4xx status, such as 401, 403, or 451; nothing was parsed.", True),
        BranchDefinition(UNREACHABLE, "The host does not exist, resolves to a private, loopback, or link-local address the connector never connects to, or presents a certificate that fails TLS verification; nothing was read.", True),
        BranchDefinition(INVALID_RESPONSE, "The response is not a supported feed: an HTML page, an unsupported media type, malformed XML or JSON, a document larger than maxDocumentBytes, or a broken or overlong redirect chain.", True),
        BranchDefinition(DEFECT, "The input is invalid, such as a URL that is not absolute http or https, carries user information, or names a port for plain http; nothing was sent.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DISCOVER_FEEDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, DISCOVER_FEEDS_OPERATION_ID),
    (
        BranchDefinition(DISCOVERED, "The page was read; the result lists every advertised feed, possibly none.", False),
        BranchDefinition(NOT_FOUND, "The site answered 404 Not Found or 410 Gone for the page URL or its redirect target.", True),
        BranchDefinition(PROVIDER_REJECTED, "The site refused the request with another 4xx status, such as 401, 403, or 451; nothing was parsed.", True),
        BranchDefinition(UNREACHABLE, "The host does not exist, resolves to a private, loopback, or link-local address the connector never connects to, or presents a certificate that fails TLS verification; nothing was read.", True),
        BranchDefinition(INVALID_RESPONSE, "The response is not an HTML page or has a broken or overlong redirect chain.", True),
        BranchDefinition(DEFECT, "The input is invalid, such as a URL that is not absolute http or https, carries user information, or names a port for plain http; nothing was sent.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

READ_SITEMAP_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, READ_SITEMAP_OPERATION_ID),
    (
        BranchDefinition(READ, "The sitemap was downloaded and parsed; the result holds the matching entries or child sitemaps and the validators for the next conditional GET.", False),
        BranchDefinition(NOT_MODIFIED, "The site answered 304 Not Modified to the conditional GET; the result holds only the refreshed validators.", True),
        BranchDefinition(NOT_FOUND, "The site answered 404 Not Found or 410 Gone for the sitemap URL or its redirect target.", True),
        BranchDefinition(PROVIDER_REJECTED, "The site refused the request with another 4xx status, such as 401, 403, or 451; nothing was parsed.", True),
        BranchDefinition(UNREACHABLE, "The host does not exist, resolves to a private, loopback, or link-local address the connector never connects to, or presents a certificate that fails TLS verification; nothing was read.", True),
        BranchDefinition(INVALID_RESPONSE, "The response is not a sitemap: an unsupported media type, malformed XML or gzip, a root other than urlset or sitemapindex, a document larger than maxDocumentBytes, or a broken or overlong redirect chain.", True),
        BranchDefinition(DEFECT, "The input is invalid, such as a URL that is not absolute http or https, a pathPrefix that does not start with a slash, or a limit out of range; nothing was sent.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

READ_PAGE_METADATA_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, READ_PAGE_METADATA_OPERATION_ID),
    (
        BranchDefinition(READ, "The page was read; every metadata field the page declares is set and the others are empty.", False),
        BranchDefinition(NOT_FOUND, "The site answered 404 Not Found or 410 Gone for the page URL or its redirect target.", True),
        BranchDefinition(PROVIDER_REJECTED, "The site refused the request with another 4xx status, such as 401, 403, or 451; nothing was parsed.", True),
        BranchDefinition(UNREACHABLE, "The host does not exist, resolves to a private, loopback, or link-local address the connector never connects to, or presents a certificate that fails TLS verification; nothing was read.", True),
        BranchDefinition(INVALID_RESPONSE, "The response is not an HTML page or has a broken or overlong redirect chain.", True),
        BranchDefinition(DEFECT, "The input is invalid, such as a URL that is not absolute http or https, carries user information, or names a port for plain http; nothing was sent.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

READ_PAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, READ_PAGE_OPERATION_ID),
    (
        BranchDefinition(READ, "The page was downloaded and its readable text extracted; the result holds the text, the page metadata, and the validators for the next conditional GET.", False),
        BranchDefinition(NOT_MODIFIED, "The site answered 304 Not Modified to the conditional GET; the result holds only the refreshed validators and no text.", True),
        BranchDefinition(NOT_FOUND, "The site answered 404 Not Found or 410 Gone for the page URL or its redirect target.", True),
        BranchDefinition(PROVIDER_REJECTED, "The site refused the request with another 4xx status, such as 401, 403, or 451; nothing was parsed.", True),
        BranchDefinition(UNREACHABLE, "The host does not exist, resolves to a private, loopback, or link-local address the connector never connects to, or presents a certificate that fails TLS verification; nothing was read.", True),
        BranchDefinition(INVALID_RESPONSE, "The response is not an HTML or plain-text page: another media type, a page larger than maxDocumentBytes, or a broken or overlong redirect chain.", True),
        BranchDefinition(DEFECT, "The input is invalid, such as a URL that is not absolute http or https, carries user information, or names a port for plain http, or a maxTextCharacters out of range; nothing was sent.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
