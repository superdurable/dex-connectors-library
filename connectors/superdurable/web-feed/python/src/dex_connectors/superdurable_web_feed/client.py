# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public HTTPS client and query operations for public Web Feeds documents."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from typing import Generic, TypeVar

import httpx
from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt
from dex_connectors.sdk.providerhttp import AddressRefusal, new_provider_http_client

from ._feed import read_feed
from ._fetch import (
    Document,
    FetchFailure,
    fetch,
    invalid_response,
    request_url,
    safe_header,
    transport_failure,
)
from ._generated import definitions
from ._generated.config import Config as Config
from ._generated.timestamps import canonical_go_timestamp
from ._html import Head, html_tree, page
from ._sitemap import read_sitemap
from .models import (
    DiscoveredFeeds,
    DiscoverFeedsInput,
    Feed,
    Page,
    PageMetadata,
    ReadFeedInput,
    ReadPageInput,
    ReadPageMetadataInput,
    ReadSitemapInput,
    Sitemap,
)

InputT = TypeVar(
    "InputT",
    bound=ReadFeedInput | DiscoverFeedsInput | ReadSitemapInput | ReadPageMetadataInput | ReadPageInput,
)
OutputT = TypeVar("OutputT", bound=Feed | DiscoveredFeeds | Sitemap | PageMetadata | Page)


def _validate(selection: object) -> None:
    if isinstance(selection, ReadSitemapInput):
        if not 0 <= selection.limit <= 2000:
            raise ValueError("limit must be from 1 through 2000")
        if selection.path_prefix and not selection.path_prefix.startswith("/"):
            raise ValueError("pathPrefix must start with a slash, such as /blog/")
        if len(selection.path_prefix.encode()) > 512 or any(mark in selection.path_prefix for mark in "?#"):
            raise ValueError("pathPrefix must be a URL path of at most 512 bytes without a query or fragment")
    if isinstance(selection, ReadFeedInput):
        if not 0 <= selection.limit <= 200:
            raise ValueError("limit must be from 1 through 200")
        if not 0 <= selection.max_summary_characters <= 4000:
            raise ValueError("maxSummaryCharacters must be from 1 through 4000")
    if isinstance(selection, ReadPageInput) and not 0 <= selection.max_text_characters <= 100000:
        raise ValueError("maxTextCharacters must be from 1 through 100000")


class _Reader(Generic[InputT, OutputT]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        input_type: type[InputT],
        output_type: type[OutputT],
        parse: Callable[[Document, InputT], OutputT],
    ) -> None:
        self._client = client
        self._definition = definition
        self._input = input_type
        self._output = output_type
        self._parse = parse

    def definition(self) -> QueryDefinition:
        """Return the stable Query contract used when registering its Step."""
        return self._definition

    async def invoke(self, call: Call, input: InputT) -> QueryAttempt[OutputT]:
        """Read one document, preserving conditional requests, branches and Retry."""
        operation = self._definition.operation.operation_id
        try:
            if not isinstance(input, self._input):
                raise ValueError("input has the wrong operation type")
            url = request_url(input.url)
            _validate(input)
            etag = getattr(input, "etag", "")
            modified = getattr(input, "last_modified", "")
            if not safe_header(etag, 1024) or not safe_header(modified, 1024):
                raise ValueError("validators must be at most 1024 printable ASCII characters")
        except (TypeError, ValueError) as error:
            return QueryAttempt.branch_result(
                "defect",
                self._output(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION,
                    "web-feed",
                    operation,
                    "the supplied input is invalid" if isinstance(error, TypeError) else str(error),
                ),
            )
        try:
            document = await fetch(
                self._client._http,
                self._client._config,
                operation,
                url,
                etag,
                modified,
                self._client._clock(),
            )
            branch = "discovered" if operation == "discoverFeeds" else "read"
            if document.status == 304:
                output = self._output()
                branch = "notModified"
            else:
                try:
                    output = self._parse(document, input)
                except (ValueError, LookupError, RecursionError) as error:
                    raise invalid_response("the provider document cannot be parsed") from error
            output = replace(
                output,
                final_url=document.url,
                fetched_at=canonical_go_timestamp(
                    self._client._clock().astimezone(UTC).isoformat(), "fetchedAt"
                ),
            )
            if isinstance(output, (Page, Sitemap, Feed)):
                output = replace(output, etag=document.etag, last_modified=document.last_modified)
            if isinstance(output, Page):
                output = replace(output, status_code=document.status)
            return QueryAttempt.branch_result(branch, output, Receipt())
        except (httpx.TransportError, AddressRefusal, TimeoutError) as error:
            failure = transport_failure(error)
        except httpx.InvalidURL:
            failure = FetchFailure("defect", FailureKind.VALIDATION, "the URL cannot be requested")
        except FetchFailure as error:
            failure = error
        classified = Failure(failure.kind, "web-feed", operation, str(failure))
        if failure.branch == "retry":
            return QueryAttempt.retry(classified, failure.delay)
        return QueryAttempt.branch_result(failure.branch, self._output(), Receipt(), classified)


class Client:
    """Bind the five public readers to a DNS-pinned, public-HTTPS-only transport.

    Close the client after the Worker stops. Tests may inject an HTTPX mock transport.
    """

    def __init__(
        self,
        config: Config,
        http_client: httpx.AsyncClient | None = None,
        *,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if config.timeout_seconds < 1 or not math.isfinite(config.timeout_seconds):
            raise ValueError("configuration timeout must be at least one second")
        if (
            not 1024 <= config.max_page_bytes <= 67108864
            or not 1024 <= config.max_document_bytes <= 268435456
        ):
            raise ValueError("configuration document or page byte limit is out of range")
        if not config.user_agent or not safe_header(config.user_agent, 256):
            raise ValueError("configuration userAgent must be 1 to 256 printable ASCII characters")
        self._config = config
        self._clock = clock or (lambda: datetime.now(UTC))
        if http_client is None:
            self._http = new_provider_http_client(config.timeout_seconds, address_policy="publicHTTPS")
        else:
            transport = getattr(http_client, "_transport", None)
            if type(transport) is not httpx.MockTransport:
                raise ValueError("custom HTTP clients require an in-memory mock transport")
            # Isolate the mock transport from the supplied client's mounts, hooks, auth and cookies.
            self._http = httpx.AsyncClient(transport=transport, trust_env=False)

    def read_feed(self) -> _Reader[ReadFeedInput, Feed]:
        """Read RSS, RDF, Atom or JSON Feed entries."""
        return _Reader(
            self,
            definitions.READ_FEED_DEFINITION,
            ReadFeedInput,
            Feed,
            lambda doc, selection: read_feed(doc.body, doc.charset, doc.url, selection),
        )

    def discover_feeds(self) -> _Reader[DiscoverFeedsInput, DiscoveredFeeds]:
        """List alternate feed links advertised by one HTML page."""
        return _Reader(
            self,
            definitions.DISCOVER_FEEDS_DEFINITION,
            DiscoverFeedsInput,
            DiscoveredFeeds,
            lambda doc, _: Head(html_tree(doc.body, doc.charset), doc.url).feeds(doc.truncated),
        )

    def read_sitemap(self) -> _Reader[ReadSitemapInput, Sitemap]:
        """Read one URL set or sitemap index with optional filters."""
        return _Reader(
            self,
            definitions.READ_SITEMAP_DEFINITION,
            ReadSitemapInput,
            Sitemap,
            lambda doc, selection: read_sitemap(doc.body, doc.charset, doc.url, selection),
        )

    def read_page_metadata(self) -> _Reader[ReadPageMetadataInput, PageMetadata]:
        """Read article metadata and canonical links from an HTML prefix."""
        return _Reader(
            self,
            definitions.READ_PAGE_METADATA_DEFINITION,
            ReadPageMetadataInput,
            PageMetadata,
            lambda doc, _: Head(html_tree(doc.body, doc.charset), doc.url).metadata(doc.truncated),
        )

    def read_page(self) -> _Reader[ReadPageInput, Page]:
        """Read bounded article or plain text with conditional GET support."""
        return _Reader(
            self,
            definitions.READ_PAGE_DEFINITION,
            ReadPageInput,
            Page,
            lambda doc, selection: page(
                doc.body, doc.url, doc.media, doc.charset, selection.max_text_characters or 20000
            ),
        )

    async def aclose(self) -> None:
        """Release the transport owned by this client."""
        await self._http.aclose()
