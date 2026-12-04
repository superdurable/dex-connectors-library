# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Customer.io customer lookup with Go-compatible outcomes."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parseaddr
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
    GET_CAMPAIGN_DEFINITION,
    GET_CAMPAIGN_METRICS_DEFINITION,
    GET_CUSTOMERS_BY_EMAIL_DEFINITION,
    LIST_CAMPAIGNS_DEFINITION,
)
from .models import (
    CampaignMetrics,
    CampaignsPage,
    CampaignSummary,
    CustomerLookupPage,
    GetCampaignInput,
    GetCampaignMetricsInput,
    GetCustomersByEmailInput,
    ListCampaignsInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


_Output = TypeVar("_Output")


def _valid_email(email: object) -> bool:
    if not isinstance(email, str) or not email or email.strip() != email:
        return False
    try:
        byte_count = len(email.encode("utf-8"))
    except UnicodeEncodeError:
        return False
    return (
        byte_count <= 320
        and parseaddr(email)[1] == email
        and "@" in email
        and not any(ord(character) < 0x20 or ord(character) == 0x7F for character in email)
    )


def _decode_customers(body: bytes, email: str) -> CustomerLookupPage:
    raw: Any = json.loads(body)
    if not isinstance(raw, dict) or not isinstance(raw.get("results"), list):
        raise ValueError("customer results are missing")
    customer_ids: list[str] = []
    for result in raw["results"]:
        if not isinstance(result, dict) or not isinstance(result.get("cio_id"), str) or not result["cio_id"]:
            raise ValueError("customer ID is missing")
        customer_ids.append(result["cio_id"])
    return CustomerLookupPage(email, tuple(customer_ids))


class Client:
    """Resolve a private key per call and look up customers."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Customer.io configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Customer.io request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_customers_by_email(self) -> GetCustomersByEmailOperation:
        """Bind the getCustomersByEmail Query to this client."""
        return GetCustomersByEmailOperation(self)

    def get_campaign(self) -> GetCampaignOperation:
        """Bind the GetCampaign query to this App API connection."""
        return GetCampaignOperation(self)

    def list_campaigns(self) -> ListCampaignsOperation:
        """Bind the ListCampaigns query to this App API connection."""
        return ListCampaignsOperation(self)

    def get_campaign_metrics(self) -> GetCampaignMetricsOperation:
        """Bind the GetCampaignMetrics query to this App API connection."""
        return GetCampaignMetricsOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get_path(self, call: Call, path: str) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            private_key = credential.private_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(private_key):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers={"Accept": "application/json", "Authorization": "Bearer " + private_key},
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetCustomersByEmailOperation:
    """Look up Customer.io profile IDs by exact email address."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query worker."""
        return GET_CUSTOMERS_BY_EMAIL_DEFINITION

    async def invoke(self, call: Call, input: GetCustomersByEmailInput) -> QueryAttempt[CustomerLookupPage]:
        """Classify customer lookup outcomes consistently with Go."""
        if not isinstance(input, GetCustomersByEmailInput) or not _valid_email(input.email):
            return _invalid_input("getCustomersByEmail", CustomerLookupPage())
        path = "/v1/customers?" + urlencode({"email": input.email})
        return await _read(
            self.client,
            call,
            path,
            "getCustomersByEmail",
            "found",
            CustomerLookupPage(),
            lambda body: _decode_customers(body, input.email),
        )


def _invalid_input(operation: str, empty: _Output) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(
        "defect",
        empty,
        Receipt(),
        Failure(FailureKind.VALIDATION, "customerio", operation, "Invalid Customer.io query input"),
    )


async def _read(
    client: Client,
    call: Call,
    path: str,
    operation: str,
    success: str,
    empty: _Output,
    decode: Callable[[bytes], _Output],
    *,
    supports_not_found: bool = False,
) -> QueryAttempt[_Output]:
    exchange = await client._get_path(call, path)

    def failure(kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "customerio", operation, message)

    def branch(name: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(name, empty, Receipt(), failure(kind, message))

    if exchange.error == "credential":
        return branch(
            "defect", FailureKind.AUTHENTICATION, "Customer.io credentials are unavailable or invalid"
        )
    if exchange.error == "request":
        return QueryAttempt.retry(failure(FailureKind.TRANSPORT, "Customer.io request failed"), 0)
    if exchange.status == 429 or exchange.status == 408 or exchange.status >= 500:
        kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
        return QueryAttempt.retry(failure(kind, "Customer.io temporarily unavailable"), exchange.retry_after)
    if exchange.status == 404 and supports_not_found:
        return branch("notFound", FailureKind.NOT_FOUND, "Customer.io campaign was not found")
    if exchange.status != 200:
        return branch(
            "providerRejected", FailureKind.PROVIDER_REJECTION, f"Customer.io rejected HTTP {exchange.status}"
        )
    if exchange.error == "too_large":
        return branch(
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Customer.io response exceeded the configured limit",
        )
    if exchange.error:
        return QueryAttempt.retry(failure(FailureKind.TRANSPORT, "Customer.io response was interrupted"), 0)
    try:
        output = decode(exchange.body)
    except (ValueError, TypeError, KeyError, OverflowError):
        return branch("invalidResponse", FailureKind.PROTOCOL, "Customer.io returned invalid query data")
    return QueryAttempt.branch_result(success, output, Receipt())


def _fields(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("missing Customer.io response object")
    return {key.lower(): item for key, item in value.items()}


def _positive_id(value: object) -> bool:
    return type(value) is int and 0 < value < (1 << 63)


def _campaign(value: Any) -> CampaignSummary:
    fields = _fields(value)
    identifier, name = fields.get("id"), fields.get("name")
    if (
        not isinstance(identifier, int)
        or not _positive_id(identifier)
        or not isinstance(name, str)
        or not name.strip()
    ):
        raise ValueError("missing campaign identity")
    active, state = fields.get("active"), fields.get("state")
    if (active is not None and type(active) is not bool) or (
        state is not None and not isinstance(state, str)
    ):
        raise ValueError("invalid campaign data")
    return CampaignSummary(identifier, name, active or False, state or "")


def _campaigns(body: bytes) -> CampaignsPage:
    rows = _fields(json.loads(body)).get("campaigns")
    if not isinstance(rows, list):
        raise ValueError("missing campaigns")
    return CampaignsPage(tuple(_campaign(row) for row in rows))


def _metrics(body: bytes, identifier: int) -> CampaignMetrics:
    series = _fields(_fields(json.loads(body)).get("metric")).get("series")
    if not isinstance(series, dict):
        raise ValueError("missing campaign metrics")
    output = {}
    for name, values in series.items():
        if (
            not name
            or not isinstance(values, list)
            or any(
                count is not None and (type(count) is not int or not 0 <= count < (1 << 63))
                for count in values
            )
        ):
            raise ValueError("invalid campaign metric")
        output[name] = tuple(0 if count is None else count for count in values)
    return CampaignMetrics(identifier, output)


class GetCampaignOperation:
    """Execute the GetCampaign App API query inside a Dex Step."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest query definition."""
        return GET_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: GetCampaignInput) -> QueryAttempt[CampaignSummary]:
        """Resolve credentials and classify one bounded App API response."""
        if not isinstance(input, GetCampaignInput) or not _positive_id(input.campaign_id):
            return _invalid_input("getCampaign", CampaignSummary())
        return await _read(
            self.client,
            call,
            f"/v1/campaigns/{input.campaign_id}",
            "getCampaign",
            "found",
            CampaignSummary(),
            lambda body: _campaign(_fields(json.loads(body)).get("campaign")),
            supports_not_found=True,
        )


class ListCampaignsOperation:
    """Execute the ListCampaigns App API query inside a Dex Step."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest query definition."""
        return LIST_CAMPAIGNS_DEFINITION

    async def invoke(self, call: Call, input: ListCampaignsInput) -> QueryAttempt[CampaignsPage]:
        """Resolve credentials and classify one bounded App API response."""
        return await _read(
            self.client, call, "/v1/campaigns", "listCampaigns", "listed", CampaignsPage(), _campaigns
        )


class GetCampaignMetricsOperation:
    """Execute the GetCampaignMetrics App API query inside a Dex Step."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest query definition."""
        return GET_CAMPAIGN_METRICS_DEFINITION

    async def invoke(self, call: Call, input: GetCampaignMetricsInput) -> QueryAttempt[CampaignMetrics]:
        """Resolve credentials and classify one bounded App API response."""
        empty = CampaignMetrics(0, {})
        if (
            not isinstance(input, GetCampaignMetricsInput)
            or not _positive_id(input.campaign_id)
            or not _positive_id(input.start_unix)
            or not _positive_id(input.end_unix)
            or not 0 < input.end_unix - input.start_unix <= 10 * 366 * 86400
            or input.resolution not in ("hours", "days", "weeks", "months")
        ):
            return _invalid_input("getCampaignMetrics", empty)
        query = urlencode(
            {"end": input.end_unix, "res": input.resolution, "start": input.start_unix, "version": 2}
        )
        return await _read(
            self.client,
            call,
            f"/v1/campaigns/{input.campaign_id}/metrics?{query}",
            "getCampaignMetrics",
            "found",
            empty,
            lambda body: _metrics(body, input.campaign_id),
            supports_not_found=True,
        )
