# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Contentful provider reads and Go-compatible branch classification."""

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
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
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from ._generated import definitions
from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import (
    GET_ENTRY_DEFINITION as GET_ENTRY_DEFINITION,
)
from ._generated.definitions import (
    GET_ENTRY_OPERATION_ID as GET_ENTRY_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_ENTRIES_DEFINITION as LIST_ENTRIES_DEFINITION,
)
from ._generated.definitions import (
    LIST_ENTRIES_OPERATION_ID as LIST_ENTRIES_OPERATION_ID,
)
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from .models import (
    ContentfulPageInput,
    ContentfulReadOutput,
    GetAssetInput,
    GetContentTypeInput,
    GetEntryInput,
    GetEntryOutput,
    GetSpaceInput,
    ListEntriesInput,
    ListEntriesOutput,
)

_IDENTIFIER = re.compile(r"[A-Za-z0-9_-]+")
_DEFAULT_BASE_URL = "https://cdn.contentful.com"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2097152
_STATUS_KINDS = {
    401: FailureKind.AUTHENTICATION,
    403: FailureKind.AUTHORIZATION,
    400: FailureKind.VALIDATION,
    422: FailureKind.VALIDATION,
}

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A terminal or retry attempt whose empty value the calling operation supplies."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("contentful configuration is required")
        if credentials is None:
            raise ValueError("contentful credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("contentful timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL).rstrip("/")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def get_entry(self) -> "GetEntryOperation":
        """Bind the getEntry Query to this client."""
        return GetEntryOperation(self)

    def list_entries(self) -> "ListEntriesOperation":
        """Bind the listEntries Query to this client."""
        return ListEntriesOperation(self)

    def get_asset(self) -> "GetAssetOperation":
        """Read a published asset."""
        return GetAssetOperation(self)

    def list_assets(self) -> "ListAssetsOperation":
        """List one page of published assets."""
        return ListAssetsOperation(self)

    def get_content_type(self) -> "GetContentTypeOperation":
        """Read a published content type."""
        return GetContentTypeOperation(self)

    def list_content_types(self) -> "ListContentTypesOperation":
        """List one page of content types."""
        return ListContentTypesOperation(self)

    def get_space(self) -> "GetSpaceOperation":
        """Read the space metadata."""
        return GetSpaceOperation(self)

    def list_locales(self) -> "ListLocalesOperation":
        """List one page of environment locales."""
        return ListLocalesOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def send(
        self, call: Call, operation: str, path: str, query: dict[str, str], has_not_found: bool
    ) -> Any:
        """Send one GET and classify it exactly like the Go send helper.

        Returns the decoded JSON document on success, or an _Outcome.
        """
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _outcome(
                DEFECT, operation, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        token = credentials.delivery_token.reveal()
        if not token or not is_header_safe_credential(token):
            return _outcome(DEFECT, operation, FailureKind.AUTHENTICATION, "connection credential is invalid")
        address = self.base_url + path
        if query:
            address += "?" + urlencode(sorted(query.items()))
        try:
            request = self.http_client.build_request(
                "GET",
                address,
                headers={
                    "Accept": "application/json",
                    "User-Agent": "superdurable-contentful/0.1",
                    "Authorization": "Bearer " + token,
                },
            )
        except (httpx.HTTPError, ValueError):
            return _outcome(DEFECT, operation, FailureKind.LOCAL_DEFECT, "request could not be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _outcome("", operation, FailureKind.AVAILABILITY, "provider request failed", is_retry=True)
        try:
            status = response.status_code
            if status in (408, 409, 429) or status >= 500:
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                return _outcome("", operation, kind, "provider is temporarily unavailable", True, retry_after)
            if status == 404 and has_not_found:
                return _outcome(NOT_FOUND, operation, FailureKind.NOT_FOUND, "resource was not found")
            if status != 200:
                kind = _STATUS_KINDS.get(status, FailureKind.PROVIDER_REJECTION)
                return _outcome(
                    PROVIDER_REJECTED, operation, kind, f"provider rejected the request with HTTP {status}"
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _outcome(
                    INVALID_RESPONSE,
                    operation,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _outcome(
                    "",
                    operation,
                    FailureKind.AVAILABILITY,
                    "provider response was interrupted",
                    is_retry=True,
                )
            try:
                document = json.loads(body, parse_constant=_invalid_number)
            except (ValueError, RecursionError):
                return _outcome(
                    INVALID_RESPONSE, operation, FailureKind.PROTOCOL, "provider returned malformed JSON"
                )
            if _contains_delivery_token(document, body, token):
                return _outcome(
                    DEFECT,
                    operation,
                    FailureKind.AUTHENTICATION,
                    "provider returned the connection credential",
                )
            return document
        finally:
            await response.aclose()


class GetEntryOperation:
    """Get one published Contentful entry."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Contentful client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_ENTRY_DEFINITION

    async def invoke(self, call: Call, input: GetEntryInput) -> QueryAttempt[GetEntryOutput]:
        """Validate, read once, then select a branch or safe retry."""
        operation = "getEntry"
        if not isinstance(input, GetEntryInput) or not (
            _is_id(input.space_id) and _is_id(input.environment_id) and _is_id(input.entry_id)
        ):
            return _failed(
                operation,
                DEFECT,
                GetEntryOutput(),
                FailureKind.VALIDATION,
                "space, environment, and entry IDs are required",
            )
        query: dict[str, str] = {}
        response = await self.client.send(
            call,
            operation,
            f"/spaces/{input.space_id}/environments/{input.environment_id}/entries/{input.entry_id}",
            query,
            True,
        )
        if isinstance(response, _Outcome):
            return response.with_empty(GetEntryOutput())
        if not has_response_shape(response, "sys"):
            return _failed(
                operation,
                INVALID_RESPONSE,
                GetEntryOutput(),
                FailureKind.PROTOCOL,
                "provider returned an incomplete response",
            )
        return QueryAttempt.branch_result("found", GetEntryOutput(response), Receipt())


class ListEntriesOperation:
    """List one page of published Contentful entries."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Contentful client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_ENTRIES_DEFINITION

    async def invoke(self, call: Call, input: ListEntriesInput) -> QueryAttempt[ListEntriesOutput]:
        """Validate, read once, then select a branch or safe retry."""
        operation = "listEntries"
        if not isinstance(input, ListEntriesInput) or not (
            _is_id(input.space_id)
            and _is_id(input.environment_id)
            and (query := _pagination(input)) is not None
        ):
            return _failed(
                operation,
                DEFECT,
                ListEntriesOutput(),
                FailureKind.VALIDATION,
                "invalid space, environment, limit, or skip",
            )
        response = await self.client.send(
            call,
            operation,
            f"/spaces/{input.space_id}/environments/{input.environment_id}/entries",
            query,
            False,
        )
        if isinstance(response, _Outcome):
            return response.with_empty(ListEntriesOutput())
        if not has_response_shape(response, "items"):
            return _failed(
                operation,
                INVALID_RESPONSE,
                ListEntriesOutput(),
                FailureKind.PROTOCOL,
                "provider returned an incomplete response",
            )
        return QueryAttempt.branch_result("listed", ListEntriesOutput(response), Receipt())


def has_response_shape(document: Any, key: str) -> bool:
    """Apply the Go hasResponseShape check to a decoded JSON document."""
    if key == "array":
        return isinstance(document, list)
    if not isinstance(document, dict) or document.get(key) is None:
        return False
    value = document[key]
    if key in ("items", "matches"):
        return isinstance(value, list)
    if key == "id":
        return isinstance(value, str) and value != ""
    if key == "sys":
        return isinstance(value, dict)
    return True


def _outcome(
    branch: str,
    operation: str,
    kind: FailureKind,
    message: str,
    is_retry: bool = False,
    retry_after_seconds: float = 0,
) -> _Outcome:
    return _Outcome(branch, Failure(kind, CONNECTOR_ID, operation, message), is_retry, retry_after_seconds)


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _is_id(value: object) -> bool:
    return isinstance(value, str) and _IDENTIFIER.fullmatch(value) is not None


Config.__doc__ = "Contentful HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Contentful Content Delivery API token, resolved anew for every provider attempt."


def _invalid_number(value: str) -> None:
    raise ValueError("invalid JSON number")


def _contains_delivery_token(document: Any, body: bytes, token: str) -> bool:
    if token.encode() in body:
        return True
    pending = [document]
    while pending:
        value = pending.pop()
        if isinstance(value, str) and token in value:
            return True
        if isinstance(value, list):
            pending.extend(value)
        elif isinstance(value, dict):
            pending.extend(value.keys())
            pending.extend(value.values())
    return False


def _pagination(input: ContentfulPageInput | ListEntriesInput) -> dict[str, str] | None:
    if type(input.limit) is not int or not 0 <= input.limit <= 1000:
        return None
    if type(input.skip) is not int or not 0 <= input.skip <= (1 << 63) - 1:
        return None
    query = {}
    if input.limit:
        query["limit"] = str(input.limit)
    if input.skip:
        query["skip"] = str(input.skip)
    return query


async def _read_delivery_resource(
    client: Client, call: Call, operation: str, path: str, query: dict[str, str], collection: bool
) -> QueryAttempt[ContentfulReadOutput]:
    response = await client.send(call, operation, path, query, not collection)
    if isinstance(response, _Outcome):
        return response.with_empty(ContentfulReadOutput())
    if not has_response_shape(response, "items" if collection else "sys"):
        return _failed(
            operation,
            INVALID_RESPONSE,
            ContentfulReadOutput(),
            FailureKind.PROTOCOL,
            "provider returned an incomplete response",
        )
    return QueryAttempt.branch_result(
        LISTED if collection else FOUND, ContentfulReadOutput(response), Receipt()
    )


class GetAssetOperation:
    """Read a published asset."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Contentful client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation and retry policy."""
        return definitions.GET_ASSET_DEFINITION

    async def invoke(self, call: Call, input: GetAssetInput) -> QueryAttempt[ContentfulReadOutput]:
        """Validate the selection and return the provider outcome."""
        if not (
            isinstance(input, GetAssetInput)
            and _is_id(input.space_id)
            and _is_id(input.environment_id)
            and _is_id(input.asset_id)
        ):
            return _failed(
                "getAsset",
                DEFECT,
                ContentfulReadOutput(),
                FailureKind.VALIDATION,
                "invalid delivery resource selection",
            )
        return await _read_delivery_resource(
            self.client,
            call,
            "getAsset",
            f"/spaces/{input.space_id}/environments/{input.environment_id}/assets/{input.asset_id}",
            {},
            False,
        )


class ListAssetsOperation:
    """List one page of published assets."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Contentful client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation and retry policy."""
        return definitions.LIST_ASSETS_DEFINITION

    async def invoke(self, call: Call, input: ContentfulPageInput) -> QueryAttempt[ContentfulReadOutput]:
        """Validate the selection and return the provider outcome."""
        if not (
            isinstance(input, ContentfulPageInput)
            and _is_id(input.space_id)
            and _is_id(input.environment_id)
            and (query := _pagination(input)) is not None
        ):
            return _failed(
                "listAssets",
                DEFECT,
                ContentfulReadOutput(),
                FailureKind.VALIDATION,
                "invalid delivery resource selection",
            )
        return await _read_delivery_resource(
            self.client,
            call,
            "listAssets",
            f"/spaces/{input.space_id}/environments/{input.environment_id}/assets",
            query,
            True,
        )


class GetContentTypeOperation:
    """Read a published content type."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Contentful client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation and retry policy."""
        return definitions.GET_CONTENT_TYPE_DEFINITION

    async def invoke(self, call: Call, input: GetContentTypeInput) -> QueryAttempt[ContentfulReadOutput]:
        """Validate the selection and return the provider outcome."""
        if not (
            isinstance(input, GetContentTypeInput)
            and _is_id(input.space_id)
            and _is_id(input.environment_id)
            and _is_id(input.content_type_id)
        ):
            return _failed(
                "getContentType",
                DEFECT,
                ContentfulReadOutput(),
                FailureKind.VALIDATION,
                "invalid delivery resource selection",
            )
        return await _read_delivery_resource(
            self.client,
            call,
            "getContentType",
            f"/spaces/{input.space_id}/environments/{input.environment_id}/content_types/{input.content_type_id}",
            {},
            False,
        )


class ListContentTypesOperation:
    """List one page of content types."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Contentful client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation and retry policy."""
        return definitions.LIST_CONTENT_TYPES_DEFINITION

    async def invoke(self, call: Call, input: ContentfulPageInput) -> QueryAttempt[ContentfulReadOutput]:
        """Validate the selection and return the provider outcome."""
        if not (
            isinstance(input, ContentfulPageInput)
            and _is_id(input.space_id)
            and _is_id(input.environment_id)
            and (query := _pagination(input)) is not None
        ):
            return _failed(
                "listContentTypes",
                DEFECT,
                ContentfulReadOutput(),
                FailureKind.VALIDATION,
                "invalid delivery resource selection",
            )
        return await _read_delivery_resource(
            self.client,
            call,
            "listContentTypes",
            f"/spaces/{input.space_id}/environments/{input.environment_id}/content_types",
            query,
            True,
        )


class GetSpaceOperation:
    """Read the space metadata."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Contentful client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation and retry policy."""
        return definitions.GET_SPACE_DEFINITION

    async def invoke(self, call: Call, input: GetSpaceInput) -> QueryAttempt[ContentfulReadOutput]:
        """Validate the selection and return the provider outcome."""
        if not (isinstance(input, GetSpaceInput) and _is_id(input.space_id)):
            return _failed(
                "getSpace",
                DEFECT,
                ContentfulReadOutput(),
                FailureKind.VALIDATION,
                "invalid delivery resource selection",
            )
        return await _read_delivery_resource(
            self.client, call, "getSpace", f"/spaces/{input.space_id}", {}, False
        )


class ListLocalesOperation:
    """List one page of environment locales."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Contentful client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation and retry policy."""
        return definitions.LIST_LOCALES_DEFINITION

    async def invoke(self, call: Call, input: ContentfulPageInput) -> QueryAttempt[ContentfulReadOutput]:
        """Validate the selection and return the provider outcome."""
        if not (
            isinstance(input, ContentfulPageInput)
            and _is_id(input.space_id)
            and _is_id(input.environment_id)
            and (query := _pagination(input)) is not None
        ):
            return _failed(
                "listLocales",
                DEFECT,
                ContentfulReadOutput(),
                FailureKind.VALIDATION,
                "invalid delivery resource selection",
            )
        return await _read_delivery_resource(
            self.client,
            call,
            "listLocales",
            f"/spaces/{input.space_id}/environments/{input.environment_id}/locales",
            query,
            True,
        )
