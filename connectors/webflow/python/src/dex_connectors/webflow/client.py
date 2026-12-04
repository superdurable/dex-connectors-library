# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Webflow provider reads and Go-compatible branch classification."""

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
from ._generated.definitions import GET_COLLECTION_DEFINITION as GET_COLLECTION_DEFINITION
from ._generated.definitions import (
    GET_COLLECTION_ITEM_DEFINITION as GET_COLLECTION_ITEM_DEFINITION,
)
from ._generated.definitions import (
    GET_COLLECTION_ITEM_OPERATION_ID as GET_COLLECTION_ITEM_OPERATION_ID,
)
from ._generated.definitions import GET_LIVE_COLLECTION_ITEM_DEFINITION as GET_LIVE_COLLECTION_ITEM_DEFINITION
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_COLLECTION_ITEMS_DEFINITION as LIST_COLLECTION_ITEMS_DEFINITION,
)
from ._generated.definitions import (
    LIST_COLLECTION_ITEMS_OPERATION_ID as LIST_COLLECTION_ITEMS_OPERATION_ID,
)
from ._generated.definitions import LIST_COLLECTIONS_DEFINITION as LIST_COLLECTIONS_DEFINITION
from ._generated.definitions import (
    LIST_LIVE_COLLECTION_ITEMS_DEFINITION as LIST_LIVE_COLLECTION_ITEMS_DEFINITION,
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
    GetCollectionInput,
    GetCollectionItemInput,
    GetCollectionItemOutput,
    GetCollectionOutput,
    ListCollectionItemsInput,
    ListCollectionItemsOutput,
    ListCollectionsInput,
    ListCollectionsOutput,
)

_OBJECT_ID = re.compile(r"[0-9a-fA-F]{24}")
_DEFAULT_BASE_URL = "https://api.webflow.com/v2"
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
            raise ValueError("webflow configuration is required")
        if credentials is None:
            raise ValueError("webflow credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("webflow timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL).rstrip("/")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_collection_items(self) -> "ListCollectionItemsOperation":
        """Bind the listCollectionItems Query to this client."""
        return ListCollectionItemsOperation(self)

    def get_collection_item(self) -> "GetCollectionItemOperation":
        """Bind the getCollectionItem Query to this client."""
        return GetCollectionItemOperation(self)

    def list_collections(self) -> "ListCollectionsOperation":
        """Bind the listCollections Query to this client."""
        return ListCollectionsOperation(self)

    def get_collection(self) -> "GetCollectionOperation":
        """Bind the getCollection Query to this client."""
        return GetCollectionOperation(self)

    def list_live_collection_items(self) -> "ListLiveCollectionItemsOperation":
        """Bind the listLiveCollectionItems Query to this client."""
        return ListLiveCollectionItemsOperation(self)

    def get_live_collection_item(self) -> "GetLiveCollectionItemOperation":
        """Bind the getLiveCollectionItem Query to this client."""
        return GetLiveCollectionItemOperation(self)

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
        token = credentials.site_token.reveal()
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
                    "User-Agent": "superdurable-webflow/0.1",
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
                return json.loads(
                    body.decode("utf-8", errors="replace"), parse_constant=_reject_non_json_number
                )
            except (ValueError, UnicodeDecodeError):
                return _outcome(
                    INVALID_RESPONSE, operation, FailureKind.PROTOCOL, "provider returned malformed JSON"
                )
        finally:
            await response.aclose()


class ListCollectionItemsOperation:
    """List a page of staged CMS collection items."""

    _definition = LIST_COLLECTION_ITEMS_DEFINITION
    _path_suffix = ""
    _incomplete = "provider returned an incomplete response"

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Webflow client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return self._definition

    async def invoke(
        self, call: Call, input: ListCollectionItemsInput
    ) -> QueryAttempt[ListCollectionItemsOutput]:
        """Validate, read once, then select a branch or safe retry."""
        operation = self._definition.operation.operation_id
        if not isinstance(input, ListCollectionItemsInput) or not (
            _is_object_id(input.collection_id)
            and type(input.limit) is int
            and type(input.offset) is int
            and 0 <= input.limit <= 100
            and input.offset >= 0
        ):
            return _failed(
                operation,
                DEFECT,
                ListCollectionItemsOutput(),
                FailureKind.VALIDATION,
                "invalid collection ID, limit, or offset",
            )
        query: dict[str, str] = {}
        if input.limit > 0:
            query["limit"] = str(input.limit)
        if input.offset > 0:
            query["offset"] = str(input.offset)
        response = await self.client.send(
            call, operation, f"/collections/{input.collection_id}/items{self._path_suffix}", query, False
        )
        if isinstance(response, _Outcome):
            return response.with_empty(ListCollectionItemsOutput())
        if not has_response_shape(response, "items"):
            return _failed(
                operation,
                INVALID_RESPONSE,
                ListCollectionItemsOutput(),
                FailureKind.PROTOCOL,
                self._incomplete,
            )
        return QueryAttempt.branch_result("listed", ListCollectionItemsOutput(response), Receipt())


class ListLiveCollectionItemsOperation(ListCollectionItemsOperation):
    """Read published Webflow CMS items."""

    _definition = LIST_LIVE_COLLECTION_ITEMS_DEFINITION
    _path_suffix = "/live"
    _incomplete = "provider returned an incomplete item list"


class GetCollectionItemOperation:
    """Get one staged CMS collection item."""

    _definition = GET_COLLECTION_ITEM_DEFINITION
    _path_suffix = ""
    _incomplete = "provider returned an incomplete response"

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Webflow client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return self._definition

    async def invoke(
        self, call: Call, input: GetCollectionItemInput
    ) -> QueryAttempt[GetCollectionItemOutput]:
        """Validate, read once, then select a branch or safe retry."""
        operation = self._definition.operation.operation_id
        if not isinstance(input, GetCollectionItemInput) or not (
            _is_object_id(input.collection_id) and _is_object_id(input.item_id)
        ):
            return _failed(
                operation,
                DEFECT,
                GetCollectionItemOutput(),
                FailureKind.VALIDATION,
                "collection and item IDs must be 24 hexadecimal characters",
            )
        query: dict[str, str] = {}
        response = await self.client.send(
            call,
            operation,
            f"/collections/{input.collection_id}/items/{input.item_id}{self._path_suffix}",
            query,
            True,
        )
        if isinstance(response, _Outcome):
            return response.with_empty(GetCollectionItemOutput())
        if not has_response_shape(response, "id"):
            return _failed(
                operation,
                INVALID_RESPONSE,
                GetCollectionItemOutput(),
                FailureKind.PROTOCOL,
                self._incomplete,
            )
        return QueryAttempt.branch_result("found", GetCollectionItemOutput(response), Receipt())


class GetLiveCollectionItemOperation(GetCollectionItemOperation):
    """Read published Webflow CMS item details."""

    _definition = GET_LIVE_COLLECTION_ITEM_DEFINITION
    _path_suffix = "/live"
    _incomplete = "provider returned an incomplete item"


class ListCollectionsOperation:
    """Read the site collection list from Webflow."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LIST_COLLECTIONS_DEFINITION

    async def invoke(self, call: Call, input: ListCollectionsInput) -> QueryAttempt[ListCollectionsOutput]:
        """Validate the identifier and read the collections."""
        operation = "listCollections"
        if not isinstance(input, ListCollectionsInput) or not _is_object_id(input.site_id):
            return _failed(
                operation,
                DEFECT,
                ListCollectionsOutput(),
                FailureKind.VALIDATION,
                "site ID must be 24 hexadecimal characters",
            )
        response = await self.client.send(call, operation, f"/sites/{input.site_id}/collections", {}, True)
        if isinstance(response, _Outcome):
            return response.with_empty(ListCollectionsOutput())
        if not has_response_shape(response, "collections"):
            return _failed(
                operation,
                INVALID_RESPONSE,
                ListCollectionsOutput(),
                FailureKind.PROTOCOL,
                "provider returned an incomplete collection list",
            )
        return QueryAttempt.branch_result(LISTED, ListCollectionsOutput(response), Receipt())


class GetCollectionOperation:
    """Read one CMS collection schema from Webflow."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return GET_COLLECTION_DEFINITION

    async def invoke(self, call: Call, input: GetCollectionInput) -> QueryAttempt[GetCollectionOutput]:
        """Validate the identifier and read the collection schema."""
        operation = "getCollection"
        if not isinstance(input, GetCollectionInput) or not _is_object_id(input.collection_id):
            return _failed(
                operation,
                DEFECT,
                GetCollectionOutput(),
                FailureKind.VALIDATION,
                "collection ID must be 24 hexadecimal characters",
            )
        response = await self.client.send(call, operation, f"/collections/{input.collection_id}", {}, True)
        if isinstance(response, _Outcome):
            return response.with_empty(GetCollectionOutput())
        if not has_response_shape(response, "id"):
            return _failed(
                operation,
                INVALID_RESPONSE,
                GetCollectionOutput(),
                FailureKind.PROTOCOL,
                "provider returned an incomplete collection",
            )
        return QueryAttempt.branch_result(FOUND, GetCollectionOutput(response), Receipt())


def _reject_non_json_number(token: str) -> None:
    raise ValueError("provider returned a number outside JSON syntax")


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


def _is_object_id(value: object) -> bool:
    return isinstance(value, str) and _OBJECT_ID.fullmatch(value) is not None


Config.__doc__ = "Webflow HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Webflow site API token, resolved anew for every provider attempt."
