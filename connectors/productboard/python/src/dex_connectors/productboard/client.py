# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Productboard feature-page reads with Go-compatible outcomes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
from urllib.parse import parse_qs, urlencode, urlparse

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
from ._generated.definitions import LIST_FEATURES_DEFINITION
from .models import FeatureMetadata, FeaturesPage, ListFeaturesInput

if TYPE_CHECKING:
    from .resources import (
        ArchiveNoteOperation,
        CreateFeatureOperation,
        CreateTextNoteOperation,
        DeleteFeatureOperation,
        DeleteNoteOperation,
        GetFeatureOperation,
        GetNoteOperation,
        ListNotesOperation,
        RenameFeatureOperation,
        RenameNoteOperation,
    )

@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""
    is_not_sent: bool = False


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "productboard", "listFeatures", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[FeaturesPage]:
    return QueryAttempt.branch_result(branch, FeaturesPage(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[FeaturesPage]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_cursor(cursor: object) -> bool:
    if not isinstance(cursor, str):
        return False
    try:
        return len(cursor.encode("utf-8")) <= 2048 and not any(
            ord(character) < 32 or 127 <= ord(character) <= 159 for character in cursor
        )
    except UnicodeEncodeError:
        return False


def _is_next_page_url(scheme: str, netloc: str, path: str, base_url: str, resource: str) -> bool:
    """Accept the provider collection at the public or configured base URL."""
    if scheme == "https" and netloc == "api.productboard.com" and path == "/v2/" + resource:
        return True
    return f"{scheme}://{netloc}{path}" == base_url.rstrip("/") + "/" + resource


def _decode_page(body: bytes, base_url: str) -> FeaturesPage:
    raw: Any = json.loads(body)
    if not isinstance(raw, dict) or not isinstance(raw.get("data"), list):
        raise ValueError("missing feature data")
    features: list[FeatureMetadata] = []
    for entity in raw["data"]:
        if not isinstance(entity, dict) or not isinstance(entity.get("fields"), dict):
            raise ValueError("invalid feature")
        fields = entity["fields"]
        if (
            not isinstance(entity.get("id"), str)
            or not entity["id"]
            or entity.get("type") != "feature"
            or not isinstance(fields.get("name"), str)
            or not fields["name"].strip()
        ):
            raise ValueError("missing feature identity or name")
        features.append(FeatureMetadata(entity["id"], fields["name"]))
    return FeaturesPage(tuple(features), _next_cursor(raw, base_url, "entities"))


def _next_cursor(raw: dict[str, Any], base_url: str, resource: str) -> str:
    links = raw.get("links")
    if links is None:
        return ""
    if not isinstance(links, dict):
        raise ValueError("invalid links")
    next_url = links.get("next")
    if next_url is None:
        return ""
    if not isinstance(next_url, str):
        raise ValueError("invalid next page URL")
    next_cursor = ""
    if next_url:
        parsed = urlparse(next_url)
        if not _is_next_page_url(parsed.scheme, parsed.netloc, parsed.path, base_url, resource):
            raise ValueError("invalid next page URL")
        cursors = parse_qs(parsed.query, keep_blank_values=True).get("pageCursor", [])
        if len(cursors) != 1 or not cursors[0] or not _valid_cursor(cursors[0]):
            raise ValueError("invalid next page cursor")
        next_cursor = cursors[0]
    return next_cursor


class Client:
    """Resolve an API token per call and read selected feature metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Productboard configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Productboard request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_features(self) -> ListFeaturesOperation:
        """Bind the listFeatures Query to this client."""
        return ListFeaturesOperation(self)

    def get_feature(self) -> GetFeatureOperation:
        """Read one Productboard feature by ID."""
        from .resources import GetFeatureOperation

        return GetFeatureOperation(self)

    def create_feature(self) -> CreateFeatureOperation:
        """Create a feature below a Productboard component."""
        from .resources import CreateFeatureOperation

        return CreateFeatureOperation(self)

    def rename_feature(self) -> RenameFeatureOperation:
        """Replace the name of a Productboard feature."""
        from .resources import RenameFeatureOperation

        return RenameFeatureOperation(self)

    def delete_feature(self) -> DeleteFeatureOperation:
        """Delete one Productboard feature and its subfeatures."""
        from .resources import DeleteFeatureOperation

        return DeleteFeatureOperation(self)

    def list_notes(self) -> ListNotesOperation:
        """List one page of Productboard note metadata."""
        from .resources import ListNotesOperation

        return ListNotesOperation(self)

    def get_note(self) -> GetNoteOperation:
        """Read one note without returning its content."""
        from .resources import GetNoteOperation

        return GetNoteOperation(self)

    def create_text_note(self) -> CreateTextNoteOperation:
        """Create a Productboard text note."""
        from .resources import CreateTextNoteOperation

        return CreateTextNoteOperation(self)

    def rename_note(self) -> RenameNoteOperation:
        """Replace the title of a Productboard note."""
        from .resources import RenameNoteOperation

        return RenameNoteOperation(self)

    def archive_note(self) -> ArchiveNoteOperation:
        """Archive a Productboard note."""
        from .resources import ArchiveNoteOperation

        return ArchiveNoteOperation(self)

    def delete_note(self) -> DeleteNoteOperation:
        """Delete one Productboard note and its relationships."""
        from .resources import DeleteNoteOperation

        return DeleteNoteOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, page_cursor: str) -> _Exchange:
        query = {"fields[]": "name", "type[]": "feature"}
        if page_cursor:
            query["pageCursor"] = page_cursor
        return await self._exchange(call, "GET", "/entities?" + urlencode(query))

    async def _prepare(
        self, call: Call, method: str, path: str, payload: dict[str, Any] | None = None,
    ) -> httpx.Request | _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.api_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(token):
            return _Exchange(error="credential")
        try:
            return self.http_client.build_request(
                method, self.base_url + path, json=payload,
                headers={"Accept": "application/json", "Authorization": "Bearer " + token},
            )
        except (httpx.HTTPError, ValueError):
            return _Exchange(error="request")

    async def _exchange(
        self, call: Call, method: str, path: str, payload: dict[str, Any] | None = None,
    ) -> _Exchange:
        request = await self._prepare(call, method, path, payload)
        return request if isinstance(request, _Exchange) else await self._dispatch(request)

    async def _dispatch(self, request: httpx.Request, deadline: datetime | None = None) -> _Exchange:
        if deadline is not None:
            remaining = max(0, (deadline - datetime.now(UTC)).total_seconds())
            timeouts = request.extensions.get("timeout", {})
            request.extensions["timeout"] = {
                phase: min(timeouts.get(phase) or remaining, remaining)
                for phase in ("connect", "read", "write", "pool")
            }
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError as error:
            return _Exchange(error="request", is_not_sent=error.provably_not_sent)
        except (httpx.HTTPError, ValueError):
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


class ListFeaturesOperation:
    """Read one feature page and classify provider outcomes."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_FEATURES_DEFINITION

    async def invoke(self, call: Call, input: ListFeaturesInput) -> QueryAttempt[FeaturesPage]:
        """Classify feature listing outcomes consistently with Go."""
        if not isinstance(input, ListFeaturesInput) or not _valid_cursor(input.page_cursor):
            return _branch(
                "defect",
                FailureKind.VALIDATION,
                "page cursor contains invalid characters or exceeds 2048 bytes",
            )
        exchange = await self.client._get(call, input.page_cursor)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Productboard credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Productboard request failed")
        if exchange.status == 429:
            return _retry(
                FailureKind.RATE_LIMIT, "Productboard rate limited the request", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Productboard is temporarily unavailable", exchange.retry_after
            )
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Productboard rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Productboard response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Productboard response was interrupted")
        try:
            page = _decode_page(exchange.body, self.client.base_url)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Productboard returned invalid feature JSON"
            )
        return QueryAttempt.branch_result("listed", page, Receipt())
