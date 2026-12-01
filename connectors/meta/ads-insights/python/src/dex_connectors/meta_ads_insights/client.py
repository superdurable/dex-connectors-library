# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Meta Marketing API reads with Go-compatible provider decisions."""

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    GET_AD_DEFINITION,
    GET_INSIGHTS_DEFINITION,
    LIST_AD_SETS_DEFINITION,
    LIST_ADS_DEFINITION,
    LIST_CAMPAIGNS_DEFINITION,
)
from ._graph_error import decode_graph_error
from .models import (
    AdMetadata,
    GetAdInput,
    GetInsightsInput,
    InsightMetrics,
    InsightsPage,
    ListMarketingObjectsInput,
    MarketingObjectsPage,
)

Output = TypeVar("Output")
_NUMERIC_ID = re.compile(r"[0-9]{1,40}\Z")
_OBJECT_ID = re.compile(r"(?:act_)?[0-9]{1,40}")
_DATE_PRESET = re.compile(r"[a-z0-9_]{1,40}")
_CURSOR = re.compile(r"[A-Za-z0-9_+=/-]{1,1000}")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_COUNT = re.compile(r"[0-9]+")
_AMOUNT = re.compile(r"[0-9]+(?:\.[0-9]+)?")
_AD_FIELDS = "id,name,status,effective_status"
_INSIGHT_FIELDS = "account_id,campaign_id,adset_id,ad_id,date_start,date_stop,impressions,clicks,spend"


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A classified provider branch or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply this decision to the operation's empty output."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


def _decision(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "meta-ads-insights", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _decision(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Meta returned invalid JSON"
    ).with_empty(empty)


def _numeric_id(value: object) -> bool:
    return isinstance(value, str) and _NUMERIC_ID.fullmatch(value) is not None


class Client:
    """Resolve a User token per call and read bounded Marketing API responses."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Meta Ads Insights configuration and credentials are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Meta response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Meta timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_ad(self) -> "GetAdOperation":
        """Bind the ad Query."""
        return GetAdOperation(self)

    def list_ads(self) -> "ListAdsOperation":
        """Bind the ads collection Query."""
        return ListAdsOperation(self)

    def list_ad_sets(self) -> "ListAdSetsOperation":
        """Bind the ad sets collection Query."""
        return ListAdSetsOperation(self)

    def list_campaigns(self) -> "ListCampaignsOperation":
        """Bind the campaigns collection Query."""
        return ListCampaignsOperation(self)

    def get_insights(self) -> "GetInsightsOperation":
        """Bind the performance insights Query."""
        return GetInsightsOperation(self)

    async def aclose(self) -> None:
        """Close the owned transport."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str) -> Any:
        """Fetch JSON or classify a provider failure without exposing its body."""
        try:
            credential = await self.credentials.resolve(call)
            access_token = credential.user_access_token.reveal()
            if not is_header_safe_credential(access_token):
                raise ValueError("invalid User token")
        except (ValueError, LookupError, OSError, AttributeError):
            return _decision(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Bearer " + access_token,
                    "User-Agent": "Dex Connector (https://superdurable.io)",
                },
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Outcome(
                "",
                Failure(FailureKind.TRANSPORT, "meta-ads-insights", operation, "Meta request failed"),
                True,
            )
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.RATE_LIMIT,
                        "meta-ads-insights",
                        operation,
                        "Meta rate limited the request",
                    ),
                    True,
                    retry_after,
                )
            if status == 408 or status >= 500:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.AVAILABILITY,
                        "meta-ads-insights",
                        operation,
                        "Meta is temporarily unavailable",
                    ),
                    True,
                    retry_after,
                )
            if status >= 400:
                try:
                    error_body = await read_bounded_body(response, self.max_response_bytes)
                except (BodyTooLargeError, ProviderTransportError):
                    error_body = b""
                if access_token.encode() in error_body:
                    return _decision(
                        operation,
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "connection credentials are unavailable or invalid",
                    )
                graph_error = decode_graph_error(error_body)
                if graph_error is not None and (graph_error.is_throttled or graph_error.is_transient):
                    kind = FailureKind.RATE_LIMIT if graph_error.is_throttled else FailureKind.AVAILABILITY
                    message = (
                        "Meta rate limited the request"
                        if graph_error.is_throttled
                        else "Meta reported a transient error"
                    )
                    return _Outcome(
                        "", Failure(kind, "meta-ads-insights", operation, message), True, retry_after
                    )
            if status == 404:
                return _decision(
                    operation, "notFound", FailureKind.NOT_FOUND, "Meta did not find the resource"
                )
            if status != 200:
                return _decision(
                    operation,
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    f"Meta rejected HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _decision(
                    operation,
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Meta response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.TRANSPORT,
                        "meta-ads-insights",
                        operation,
                        "Meta response was interrupted",
                    ),
                    True,
                )
            if access_token.encode() in body:
                return _decision(
                    operation,
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "connection credentials are unavailable or invalid",
                )
            try:
                document = json.loads(body)
                if _reflects_token(document, access_token):
                    return _decision(
                        operation,
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "connection credentials are unavailable or invalid",
                    )
                return document
            except (ValueError, RecursionError):
                return _decision(
                    operation, "invalidResponse", FailureKind.PROTOCOL, "Meta returned invalid JSON"
                )
        finally:
            await response.aclose()


class GetAdOperation:
    """Read one ad's identity and delivery status from Meta Marketing API."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Meta Ads Insights client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated ad Query contract."""
        return GET_AD_DEFINITION

    async def invoke(self, call: Call, input: GetAdInput) -> QueryAttempt[AdMetadata]:
        """Classify ad lookups consistently with the Go connector."""
        empty = AdMetadata()
        if not isinstance(input, GetAdInput) or not _numeric_id(input.ad_id):
            return _decision("getAd", "defect", FailureKind.VALIDATION, "ad ID is invalid").with_empty(empty)
        query = urlencode({"fields": _AD_FIELDS})
        response = await self.client.get(call, "getAd", f"/{input.ad_id}?{query}")
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        metadata = _project_ad(response, input.ad_id)
        if metadata is None:
            return _invalid("getAd", empty)
        return QueryAttempt.branch_result("found", metadata, Receipt())


def _project_ad(value: object, requested_id: str) -> AdMetadata | None:
    if not isinstance(value, dict) or value.get("id") != requested_id:
        return None
    name = value.get("name")
    status = value.get("status")
    effective_status = value.get("effective_status")
    if (
        not isinstance(name, str)
        or not name
        or not isinstance(status, str)
        or not status
        or not isinstance(effective_status, str)
        or not effective_status
    ):
        return None
    return AdMetadata(requested_id, name, status, effective_status)


class _ListMarketingObjectsOperation:
    _definition: QueryDefinition
    _collection: str

    def __init__(self, client: Client) -> None:
        """Bind the Meta client used for one provider read per attempt."""
        if client is None:
            raise ValueError("Meta Ads Insights client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated collection Query contract."""
        return self._definition

    async def invoke(
        self, call: Call, input: ListMarketingObjectsInput
    ) -> QueryAttempt[MarketingObjectsPage]:
        """Read one ordered page and return an opaque cursor for a subsequent request."""
        operation = self._definition.operation.operation_id
        empty = MarketingObjectsPage()
        if (
            not isinstance(input, ListMarketingObjectsInput)
            or not _numeric_id(input.account_id)
            or not _valid_limit(input.limit)
            or not _optional_match(_CURSOR, input.after)
        ):
            return _decision(
                operation, "defect", FailureKind.VALIDATION, "ad account ID, limit, or cursor is invalid"
            ).with_empty(empty)
        query = _page_query(_AD_FIELDS, input.limit, input.after)
        path = f"/act_{input.account_id}/{self._collection}?" + urlencode(sorted(query.items()))
        response = await self.client.get(call, operation, path)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        try:
            rows, next_cursor = _page(response)
            objects = tuple(_collection_metadata(row) for row in rows)
        except ValueError:
            return _invalid(operation, empty)
        return QueryAttempt.branch_result("listed", MarketingObjectsPage(objects, next_cursor), Receipt())


class ListAdsOperation(_ListMarketingObjectsOperation):
    """Read one page of ads on an account."""

    _collection = "ads"
    _definition = LIST_ADS_DEFINITION


class ListAdSetsOperation(_ListMarketingObjectsOperation):
    """Read one page of ad sets on an account."""

    _collection = "adsets"
    _definition = LIST_AD_SETS_DEFINITION


class ListCampaignsOperation(_ListMarketingObjectsOperation):
    """Read one page of campaigns on an account."""

    _collection = "campaigns"
    _definition = LIST_CAMPAIGNS_DEFINITION


class GetInsightsOperation:
    """Read one page of performance metrics for an account, campaign, ad set, or ad."""

    def __init__(self, client: Client) -> None:
        """Bind the Meta client used for one provider read per attempt."""
        if client is None:
            raise ValueError("Meta Ads Insights client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated insights Query contract."""
        return GET_INSIGHTS_DEFINITION

    async def invoke(self, call: Call, input: GetInsightsInput) -> QueryAttempt[InsightsPage]:
        """Return metrics as decimal text, preserving provider precision."""
        empty = InsightsPage()
        if (
            not isinstance(input, GetInsightsInput)
            or not isinstance(input.object_id, str)
            or not _OBJECT_ID.fullmatch(input.object_id)
            or not _valid_limit(input.limit)
            or not _optional_match(_DATE_PRESET, input.date_preset)
            or not _optional_match(_CURSOR, input.after)
        ):
            return _decision(
                "getInsights",
                "defect",
                FailureKind.VALIDATION,
                "ad object ID, date preset, limit, or cursor is invalid",
            ).with_empty(empty)
        query = _page_query(_INSIGHT_FIELDS, input.limit, input.after)
        if input.date_preset:
            query["date_preset"] = input.date_preset
        response = await self.client.get(
            call, "getInsights", f"/{input.object_id}/insights?" + urlencode(sorted(query.items()))
        )
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        try:
            rows, next_cursor = _page(response)
            metrics = tuple(_metrics(row) for row in rows)
        except ValueError:
            return _invalid("getInsights", empty)
        return QueryAttempt.branch_result("listed", InsightsPage(metrics, next_cursor), Receipt())


def _page_query(fields: str, limit: int, after: str) -> dict[str, str]:
    query = {"fields": fields}
    if limit:
        query["limit"] = str(limit)
    if after:
        query["after"] = after
    return query


def _valid_limit(limit: object) -> bool:
    return type(limit) is int and 0 <= limit <= 500


def _optional_match(pattern: re.Pattern[str], value: object) -> bool:
    return isinstance(value, str) and (value == "" or pattern.fullmatch(value) is not None)


def _text(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Meta returned invalid text")
    return value


def _object(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Meta returned invalid object")
    return value


def _page(value: object) -> tuple[list[object], str]:
    payload = _object(value)
    data = payload.get("data")
    if not isinstance(data, list):
        raise ValueError("Meta returned invalid page data")
    paging_value = payload.get("paging")
    paging = {} if paging_value is None else _object(paging_value)
    cursor_value = paging.get("cursors")
    cursors = {} if cursor_value is None else _object(cursor_value)
    after = _text(cursors.get("after"))
    if not _text(paging.get("next")):
        return data, ""
    if not _CURSOR.fullmatch(after):
        raise ValueError("Meta returned invalid next-page cursor")
    return data, after


def _collection_metadata(value: object) -> AdMetadata:
    row = _object(value)
    identity = _text(row.get("id"))
    ad = _project_ad(row, identity)
    if ad is None or not _numeric_id(identity):
        raise ValueError("Meta returned invalid collection metadata")
    return ad


def _metrics(value: object) -> InsightMetrics:
    row = _object(value)
    metrics = InsightMetrics(
        account_id=_text(row.get("account_id")),
        campaign_id=_text(row.get("campaign_id")),
        ad_set_id=_text(row.get("adset_id")),
        ad_id=_text(row.get("ad_id")),
        date_start=_text(row.get("date_start")),
        date_stop=_text(row.get("date_stop")),
        impressions=_text(row.get("impressions")),
        clicks=_text(row.get("clicks")),
        spend=_text(row.get("spend")),
    )
    if (
        not metrics.account_id
        or not _DATE.fullmatch(metrics.date_start)
        or not _DATE.fullmatch(metrics.date_stop)
        or not _COUNT.fullmatch(metrics.impressions)
        or not _COUNT.fullmatch(metrics.clicks)
        or not _AMOUNT.fullmatch(metrics.spend)
    ):
        raise ValueError("Meta returned invalid insights metrics")
    return metrics


def _reflects_token(value: object, token: str) -> bool:
    if isinstance(value, str):
        return token in value
    if isinstance(value, list):
        return any(_reflects_token(item, token) for item in value)
    if isinstance(value, dict):
        return any(_reflects_token(item, token) for item in value.values())
    return False
