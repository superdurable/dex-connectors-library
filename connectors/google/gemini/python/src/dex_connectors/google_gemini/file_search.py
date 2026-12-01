# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read Gemini File Search stores using the connection's current credential."""

import json
import re
from typing import TYPE_CHECKING, TypeVar
from urllib.parse import urlencode

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    read_bounded_body,
    send_traced,
)

from ._generated.definitions import GET_FILE_SEARCH_STORE_DEFINITION, LIST_FILE_SEARCH_STORES_DEFINITION
from .models import FileSearchStore, FileSearchStoresPage, GetFileSearchStoreInput, ListFileSearchStoresInput

if TYPE_CHECKING:
    from .client import Client

_Result = TypeVar("_Result")
_STORE_NAME = re.compile(r"fileSearchStores/[a-z0-9-]{1,40}")


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "google", "fileSearchStores", message)


def _valid_token(token: str) -> bool:
    return isinstance(token, str) and len(token.encode()) <= 4096 and "\r" not in token and "\n" not in token


async def _read(client: "Client", call: Call, path: str) -> bytes | Failure:
    request = await client.build_provider_request(call, "GET", client.endpoint + path)
    if isinstance(request, Failure):
        return _failure(request.kind, request.message)
    try:
        response, _ = await send_traced(client.http_client, request)
        try:
            status = response.status_code
            if status == 200:
                return await read_bounded_body(response, client.max_response_bytes)
            if status == 404:
                return _failure(FailureKind.NOT_FOUND, "File Search store was not found")
            if status in (408, 429) or status >= 500:
                return _failure(FailureKind.AVAILABILITY, "Gemini store request is temporarily unavailable")
            return _failure(FailureKind.PROVIDER_REJECTION, f"Gemini rejected the request with HTTP {status}")
        finally:
            await response.aclose()
    except BodyTooLargeError:
        return _failure(FailureKind.RESPONSE_TOO_LARGE, "Gemini store response exceeded the limit")
    except ProviderTransportError:
        return _failure(FailureKind.TRANSPORT, "Gemini store request was interrupted")


def _failed(error: Failure, empty: _Result) -> QueryAttempt[_Result]:
    if error.kind in (FailureKind.TRANSPORT, FailureKind.AVAILABILITY):
        return QueryAttempt.retry(error)
    branch = {
        FailureKind.NOT_FOUND: "notFound",
        FailureKind.PROVIDER_REJECTION: "providerRejected",
        FailureKind.PROTOCOL: "invalidResponse",
        FailureKind.RESPONSE_TOO_LARGE: "invalidResponse",
    }.get(error.kind, "defect")
    return QueryAttempt.branch_result(branch, empty, Receipt(), error)


def _store(document: object) -> FileSearchStore:
    if not isinstance(document, dict):
        raise ValueError("expected a Gemini store object")
    values = [document.get(key, "") for key in ("name", "displayName", "embeddingModel", "createTime")]
    if not all(isinstance(value, str) for value in values) or not _STORE_NAME.fullmatch(values[0]):
        raise ValueError("invalid Gemini store metadata")
    return FileSearchStore(*values)


class ListFileSearchStoresOperation:
    """Read one page and return its continuation token."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest listing contract."""
        return LIST_FILE_SEARCH_STORES_DEFINITION

    async def invoke(
        self, call: Call, input: ListFileSearchStoresInput
    ) -> QueryAttempt[FileSearchStoresPage]:
        """Request up to twenty stores, or let Gemini choose the page size when zero."""
        empty = FileSearchStoresPage()
        if (
            type(input.page_size) is not int
            or not 0 <= input.page_size <= 20
            or not _valid_token(input.page_token)
        ):
            return _failed(_failure(FailureKind.VALIDATION, "Invalid File Search page request"), empty)
        query: dict[str, str] = {}
        if input.page_size:
            query["pageSize"] = str(input.page_size)
        if input.page_token:
            query["pageToken"] = input.page_token
        response = await _read(
            self.client, call, "/fileSearchStores" + ("?" + urlencode(query) if query else "")
        )
        if isinstance(response, Failure):
            if response.kind == FailureKind.NOT_FOUND:
                response = _failure(
                    FailureKind.PROVIDER_REJECTION, "Gemini rejected the listing with HTTP 404"
                )
            return _failed(response, empty)
        try:
            page = json.loads(response)
            if not isinstance(page, dict):
                raise ValueError
            items = page.get("fileSearchStores")
            token = page.get("nextPageToken", "")
            if (items is not None and not isinstance(items, list)) or not _valid_token(token):
                raise ValueError
            result = FileSearchStoresPage(tuple(_store(item) for item in items or ()), token)
        except (TypeError, ValueError):
            return _failed(_failure(FailureKind.PROTOCOL, "Invalid Gemini store page"), empty)
        return QueryAttempt.branch_result("listed", result, Receipt())


class GetFileSearchStoreOperation:
    """Look up a store by its provider resource name."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest lookup contract."""
        return GET_FILE_SEARCH_STORE_DEFINITION

    async def invoke(self, call: Call, input: GetFileSearchStoreInput) -> QueryAttempt[FileSearchStore]:
        """Return matching metadata or select notFound on HTTP 404."""
        empty = FileSearchStore()
        if not isinstance(input.name, str) or not _STORE_NAME.fullmatch(input.name):
            return _failed(_failure(FailureKind.VALIDATION, "Invalid File Search store name"), empty)
        response = await _read(self.client, call, "/" + input.name)
        if isinstance(response, Failure):
            return _failed(response, empty)
        try:
            store = _store(json.loads(response))
            if store.name != input.name:
                raise ValueError
        except (ValueError, TypeError):
            return _failed(_failure(FailureKind.PROTOCOL, "Invalid Gemini store metadata"), empty)
        return QueryAttempt.branch_result("found", store, Receipt())
