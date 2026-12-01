# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Search Console property, sitemap, analytics, and index inspection queries."""

from __future__ import annotations

import json
import math
import re
from datetime import date
from typing import Any, Generic, TypeVar
from urllib.parse import quote, urlencode, urlsplit

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from ._generated import definitions
from .client import Client
from .models import (
    GetSiteInput,
    GetSitemapInput,
    IndexStatusResult,
    InspectURLInput,
    ListSitemapsInput,
    QuerySearchAnalyticsInput,
    SearchAnalyticsResult,
    SearchAnalyticsRow,
    Site,
    Sitemap,
    SitemapsPage,
    URLInspectionResult,
)

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


def _http_url(value: str) -> bool:
    if not value or re.search(r"[\x00-\x1f\x7f]", value):
        return False
    try:
        url = urlsplit(value)
        if re.search(r"[%](?![a-fA-F0-9]{2})", url.path):
            return False
        return bool(
            url.scheme in ("https", "http")
            and url.netloc
            and not re.search(r"[\s@]", url.netloc)
            and not url.query
            and not url.fragment
        )
    except ValueError:
        return False


def _site_path(site: str) -> str:
    if not re.fullmatch(r"sc-domain:[A-Za-z0-9][A-Za-z0-9.\-]{1,252}", site) and not (
        site.endswith("/") and _http_url(site)
    ):
        raise ValueError("invalid property URL")
    return "/webmasters/v3/sites/" + quote(site, safe=":$&=+@")


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("invalid resource")
    return value


def _text(document: dict[str, Any], field: str) -> str:
    value = document.get(field)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("invalid text field")
    return value


def _flag(document: dict[str, Any], field: str) -> bool:
    value = document.get(field)
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValueError("invalid boolean")
    return value


def _count(document: dict[str, Any], field: str) -> int | None:
    value = document.get(field)
    if value is None:
        return None
    if type(value) is int:
        result = value
    elif isinstance(value, str) and re.fullmatch(r"-?(?:0|[1-9][0-9]*)", value):
        result = int(value)
    else:
        raise ValueError("invalid sitemap count")
    if not 0 <= result < 2**63:
        raise ValueError("invalid sitemap count")
    return result


def _sitemap(document: dict[str, Any]) -> Sitemap:
    path = _text(document, "path")
    if not _http_url(path):
        raise ValueError("invalid sitemap URL")
    return Sitemap(
        path,
        _text(document, "type"),
        _text(document, "lastSubmitted"),
        _text(document, "lastDownloaded"),
        _flag(document, "isPending"),
        _flag(document, "isSitemapsIndex"),
        _count(document, "errors"),
        _count(document, "warnings"),
    )


def _array(document: dict[str, Any], name: str, limit: int) -> list[Any]:
    entries = document.get(name)
    if entries is None:
        return []
    if not isinstance(entries, list) or len(entries) > limit:
        raise ValueError("invalid result list")
    return entries


class _Read(Generic[_Input, _Output]):
    _output: type[_Output]
    _definition: QueryDefinition
    _branch: str

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest definition for this Query."""
        return self._definition

    def _request(self, input: _Input) -> tuple[str, dict[str, Any] | None]:
        raise NotImplementedError

    def _decode(self, input: _Input, document: dict[str, Any]) -> _Output:
        raise NotImplementedError

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Validate input, send one bounded request, and select the recorded branch."""

        def failed(branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
            return QueryAttempt.branch_result(
                branch, self._output(), Receipt(), Failure(kind, "google-search-console", "read", message)
            )

        def retry(kind: FailureKind, delay: float) -> QueryAttempt[_Output]:
            return QueryAttempt.retry(
                Failure(
                    kind,
                    "google-search-console",
                    self.definition().operation.operation_id,
                    "Search Console request temporarily unavailable",
                ),
                delay,
            )

        try:
            path, payload = self._request(input)
        except (TypeError, ValueError):
            return failed("defect", FailureKind.VALIDATION, "invalid Search Console query input")
        exchange = await self.client.request(
            call,
            "GET" if payload is None else "POST",
            path,
            payload=payload,
            inspection=isinstance(input, InspectURLInput),
        )
        if exchange.error == "credential":
            return failed("defect", FailureKind.AUTHENTICATION, "Google credentials unavailable")
        if exchange.status == 429:
            return retry(FailureKind.RATE_LIMIT, exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return retry(FailureKind.AVAILABILITY, exchange.retry_after)
        if exchange.error == "too_large":
            return failed(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "response exceeds configured limit"
            )
        if exchange.error:
            return retry(FailureKind.TRANSPORT, 0)
        if exchange.status == 404:
            return failed("notFound", FailureKind.NOT_FOUND, "resource not found")
        if exchange.status != 200:
            return failed("providerRejected", FailureKind.PROVIDER_REJECTION, "Google rejected the request")
        try:
            result = self._decode(input, _object(json.loads(exchange.body)))
        except (ValueError, RecursionError, OverflowError):
            return failed("invalidResponse", FailureKind.PROTOCOL, "invalid Search Console response")
        return QueryAttempt.branch_result(self._branch, result, Receipt())


class GetSiteOperation(_Read[GetSiteInput, Site]):
    """Read a property's permission level."""

    _definition = definitions.GET_SITE_DEFINITION
    _output = Site
    _branch = "found"

    def _request(self, input: GetSiteInput) -> tuple[str, None]:
        return _site_path(input.site_url), None

    def _decode(self, input: GetSiteInput, document: dict[str, Any]) -> Site:
        permission = _text(document, "permissionLevel")
        if _text(document, "siteUrl") != input.site_url or permission not in (
            "siteOwner",
            "siteFullUser",
            "siteRestrictedUser",
            "siteUnverifiedUser",
        ):
            raise ValueError("invalid property metadata")
        return Site(input.site_url, permission)


class ListSitemapsOperation(_Read[ListSitemapsInput, SitemapsPage]):
    """List submitted sitemaps, optionally scoped to an index."""

    _definition = definitions.LIST_SITEMAPS_DEFINITION
    _output = SitemapsPage
    _branch = "listed"

    def _request(self, input: ListSitemapsInput) -> tuple[str, None]:
        path = _site_path(input.site_url) + "/sitemaps"
        if input.sitemap_index:
            if not _http_url(input.sitemap_index):
                raise ValueError("invalid sitemap index")
            path += "?" + urlencode({"sitemapIndex": input.sitemap_index})
        return path, None

    def _decode(self, input: ListSitemapsInput, document: dict[str, Any]) -> SitemapsPage:
        return SitemapsPage(tuple(_sitemap(_object(row)) for row in _array(document, "sitemap", 10000)))


class GetSitemapOperation(_Read[GetSitemapInput, Sitemap]):
    """Read one submitted sitemap and its processing counts."""

    _definition = definitions.GET_SITEMAP_DEFINITION
    _output = Sitemap
    _branch = "found"

    def _request(self, input: GetSitemapInput) -> tuple[str, None]:
        if not _http_url(input.feed_path):
            raise ValueError("invalid sitemap URL")
        return _site_path(input.site_url) + "/sitemaps/" + quote(input.feed_path, safe=":$&=+@"), None

    def _decode(self, input: GetSitemapInput, document: dict[str, Any]) -> Sitemap:
        result = _sitemap(document)
        if result.path != input.feed_path:
            raise ValueError("unexpected sitemap")
        return result


class InspectURLOperation(_Read[InspectURLInput, URLInspectionResult]):
    """Inspect Google's indexed status through the separately configured inspection API."""

    _definition = definitions.INSPECT_URL_DEFINITION
    _output = URLInspectionResult
    _branch = "inspected"

    def _request(self, input: InspectURLInput) -> tuple[str, dict[str, Any]]:
        _site_path(input.site_url)
        if not _http_url(input.inspection_url):
            raise ValueError("invalid inspection URL")
        body = {"siteUrl": input.site_url, "inspectionUrl": input.inspection_url}
        if input.language_code:
            if not re.fullmatch(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*", input.language_code):
                raise ValueError("invalid language code")
            body["languageCode"] = input.language_code
        return "/v1/urlInspection/index:inspect", body

    def _decode(self, input: InspectURLInput, document: dict[str, Any]) -> URLInspectionResult:
        status = _object(_object(document.get("inspectionResult")).get("indexStatusResult"))
        if not _text(status, "verdict"):
            raise ValueError("missing inspection verdict")
        return URLInspectionResult(
            IndexStatusResult(
                *(
                    _text(status, key)
                    for key in (
                        "verdict",
                        "coverageState",
                        "indexingState",
                        "pageFetchState",
                        "lastCrawlTime",
                        "googleCanonical",
                        "userCanonical",
                    )
                )
            )
        )


class QuerySearchAnalyticsOperation(_Read[QuerySearchAnalyticsInput, SearchAnalyticsResult]):
    """Read search traffic grouped by the requested dimensions."""

    _definition = definitions.QUERY_SEARCH_ANALYTICS_DEFINITION
    _output = SearchAnalyticsResult
    _branch = "queried"

    def _request(self, input: QuerySearchAnalyticsInput) -> tuple[str, dict[str, Any]]:
        for day in (input.start_date, input.end_date):
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day):
                raise ValueError("invalid date format")
            date.fromisoformat(day)
        if input.start_date > input.end_date or not 0 <= input.row_limit <= 25000 or input.start_row < 0:
            raise ValueError("invalid search range")
        if input.type not in ("", "web", "image", "video", "news", "discover", "googleNews", "webMultimodal"):
            raise ValueError("invalid search type")
        allowed = {
            "date",
            "hour",
            "query",
            "page",
            "country",
            "device",
            "searchAppearance",
            "brandedClassification",
        }
        if not set(input.dimensions) <= allowed or len(set(input.dimensions)) != len(input.dimensions):
            raise ValueError("invalid dimensions")
        body: dict[str, Any] = {"startDate": input.start_date, "endDate": input.end_date}
        for field, value in (
            ("type", input.type),
            ("rowLimit", input.row_limit),
            ("startRow", input.start_row),
            ("dimensions", input.dimensions),
        ):
            if value:
                body[field] = value
        return _site_path(input.site_url) + "/searchAnalytics/query", body

    def _decode(self, input: QuerySearchAnalyticsInput, document: dict[str, Any]) -> SearchAnalyticsResult:
        rows = []
        for entry in _array(document, "rows", 25000):
            row = _object(entry)
            keys = row.get("keys")
            if keys is None:
                keys = []
            if not isinstance(keys, list) or not all(isinstance(k, str) for k in keys):
                raise ValueError("invalid dimension keys")
            metrics = []
            for field in ("clicks", "impressions", "ctr", "position"):
                value = row.get(field)
                if value is None:
                    value = 0
                if (
                    type(value) not in (int, float)
                    or not math.isfinite(value)
                    or value < 0
                    or (field == "ctr" and value > 1)
                ):
                    raise ValueError("invalid search metric")
                metrics.append(float(value))
            rows.append(SearchAnalyticsRow(tuple(keys), *metrics))
        return SearchAnalyticsResult(tuple(rows), _text(document, "responseAggregationType"))
