# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Zhihuiya provider transport and Go-compatible Query decisions."""

import json
import re
from datetime import UTC, datetime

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
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_PATENT_VALUATION_DEFINITION
from .models import GetPatentValuationInput, GetPatentValuationOutput


def _opaque(value: str, limit: int = 1024) -> bool:
    return (
        isinstance(value, str) and 0 < len(value) <= limit and all(0x20 < ord(char) < 0x7F for char in value)
    )


class Client:
    """Resolve credentials for each getPatentValuation request."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if (
            config is None
            or credentials is None
            or config.timeout_seconds <= 0
            or not 0 < config.max_response_bytes <= 16 << 20
        ):
            raise ValueError("Zhihuiya configuration and credentials are required")
        self.config = config
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_http_client = http_client is None

    def get_patent_valuation(self) -> "GetPatentValuationOperation":
        """Bind the getPatentValuation Query."""
        return GetPatentValuationOperation(self)

    async def aclose(self) -> None:
        """Close the owned HTTP transport."""
        if self._owns_http_client:
            await self.http_client.aclose()


class GetPatentValuationOperation:
    """Query Zhihuiya and classify the provider outcome."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return GET_PATENT_VALUATION_DEFINITION

    def _branch(self, branch: str, kind: FailureKind) -> QueryAttempt[GetPatentValuationOutput]:
        return QueryAttempt.branch_result(
            branch,
            GetPatentValuationOutput(),
            Receipt(),
            Failure(kind, "zhihuiya", "getPatentValuation", "Zhihuiya request failed"),
        )

    def _retry(self, kind: FailureKind, delay: float = 0) -> QueryAttempt[GetPatentValuationOutput]:
        return QueryAttempt.retry(
            Failure(kind, "zhihuiya", "getPatentValuation", "Zhihuiya request failed"), delay
        )

    def _request(
        self, input: GetPatentValuationInput, credentials: Credentials
    ) -> httpx.Request | QueryAttempt[GetPatentValuationOutput]:
        token = credentials.api_key.reveal()
        if not _opaque(token) or not token.startswith("sk-"):
            return self._branch("defect", FailureKind.AUTHENTICATION)
        return self.client.http_client.build_request(
            "GET",
            "https://connect.zhihuiya.com/patent-valuation-data/patent_valuation",
            params={"patent_number": input.publication_number},
            headers={"Accept": "application/json", "Authorization": "Bearer " + token},
        )

    def _decode(
        self, body: bytes, publication_number: str, delay: float
    ) -> QueryAttempt[GetPatentValuationOutput]:
        try:
            fields = json.loads(
                body.decode("utf-8", errors="replace"),
                object_hook=lambda values: {key.casefold(): value for key, value in values.items()},
                parse_constant=_reject_constant,
            )
            if not isinstance(fields, dict) or not isinstance(fields.get("status"), bool):
                raise ValueError
            code = _integer(fields.get("error_code"))
            rows = fields.get("data")
            if rows is None:
                rows = []
            if not isinstance(rows, list):
                raise ValueError
            valuations = [_valuation(row) for row in rows]
        except (ValueError, RecursionError):
            return self._branch("invalidResponse", FailureKind.PROTOCOL)
        if not fields["status"] or code != 0:
            if code in {67200000, 67200001, 67200002}:
                return self._retry(FailureKind.RATE_LIMIT, delay)
            if code in {68300005, 68300008, 67200100}:
                return self._retry(FailureKind.AVAILABILITY, delay)
            return self._branch("providerRejected", FailureKind.PROVIDER_REJECTION)
        if not valuations:
            return self._branch("noData", FailureKind.NOT_FOUND)
        value = valuations[0]
        if (
            len(valuations) != 1
            or value is None
            or value.publication_number != publication_number
            or not value.patent_id
        ):
            return self._branch("invalidResponse", FailureKind.PROTOCOL)
        return QueryAttempt.branch_result("found", value, Receipt())

    async def invoke(
        self, call: Call, input: GetPatentValuationInput
    ) -> QueryAttempt[GetPatentValuationOutput]:
        """Read one bounded provider response without persisting credentials."""
        if not isinstance(input, GetPatentValuationInput):
            return self._branch("defect", FailureKind.VALIDATION)
        if not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{5,24}", input.publication_number):
            return self._branch("defect", FailureKind.VALIDATION)
        try:
            credentials = await self.client.credentials.resolve(call)
        except (ValueError, LookupError, OSError, AttributeError):
            return self._branch("defect", FailureKind.AUTHENTICATION)
        request = self._request(input, credentials)
        if isinstance(request, QueryAttempt):
            return request
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return self._retry(FailureKind.AVAILABILITY)
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return self._retry(FailureKind.RATE_LIMIT, delay)
            if status == 408 or status >= 500:
                return self._retry(FailureKind.AVAILABILITY, delay)
            if status == 404:
                return self._branch("noData", FailureKind.NOT_FOUND)
            if status != 200:
                kind = (
                    FailureKind.AUTHENTICATION
                    if status == 401
                    else FailureKind.AUTHORIZATION
                    if status == 403
                    else FailureKind.PROVIDER_REJECTION
                )
                return self._branch("providerRejected", kind)
            try:
                body = await read_bounded_body(response, self.client.config.max_response_bytes)
            except BodyTooLargeError:
                return self._branch("invalidResponse", FailureKind.RESPONSE_TOO_LARGE)
            except ProviderTransportError:
                return self._retry(FailureKind.AVAILABILITY)
        finally:
            await response.aclose()
        return self._decode(body, input.publication_number, delay)


def _reject_constant(value: str) -> None:
    raise ValueError("invalid JSON number")


def _integer(value: object) -> int:
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("invalid valuation integer")
    return value


def _valuation(row: object) -> GetPatentValuationOutput | None:
    if row is None:
        return None
    if not isinstance(row, dict):
        raise ValueError
    number, patent_id = row.get("pn"), row.get("patent_id")
    if (number is not None and not isinstance(number, str)) or (
        patent_id is not None and not isinstance(patent_id, str)
    ):
        raise ValueError
    scores = row.get("patsnap_patent_valuation")
    if scores is None:
        return None
    if not isinstance(scores, dict):
        raise ValueError

    def score(field: str) -> int:
        value = scores.get(field)
        return 0 if value is None else _integer(value)

    return GetPatentValuationOutput(
        publication_number=number or "",
        patent_id=patent_id or "",
        patent_value_usd=score("patent_value"),
        legal_score=score("patsnap_legal"),
        market_score=score("patsnap_market"),
        economy_score=score("patsnap_economy"),
        strategic_score=score("patsnap_strategic"),
        technology_score=score("patsnap_technology"),
    )
