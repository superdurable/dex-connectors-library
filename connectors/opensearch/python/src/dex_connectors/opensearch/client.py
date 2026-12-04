# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""OpenSearch fixed-ID writes and bounded search operations."""

import base64
import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote, urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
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

from ._generated.config import Config as _GeneratedConfig
from ._generated.config import Credentials as _GeneratedCredentials
from ._generated.definitions import (
    ABSENT,
    DEFECT,
    DELETE_DOCUMENT_DEFINITION,
    FOUND,
    GET_DOCUMENT_DEFINITION,
    INDEX_DOCUMENT_DEFINITION,
    INDEX_NOT_FOUND,
    INDEXED,
    INVALID_RESPONSE,
    NOT_FOUND,
    PROVIDER_REJECTED,
    SEARCH_DOCUMENTS_DEFINITION,
)
from .models import (
    DeletedDocument,
    DeleteDocumentInput,
    GetDocumentInput,
    IndexDocumentInput,
    IndexedDocument,
    RetrievedDocument,
    SearchDocumentsInput,
    SearchHit,
    SearchPage,
)

_INDEX = re.compile(r"^[a-z0-9.][a-z0-9._-]*$")


class Config(_GeneratedConfig):
    """Cluster URL and bounded request and response settings."""

    __slots__ = ()


class Credentials(_GeneratedCredentials):
    """Internal user and password resolved at call time."""

    __slots__ = ()


@dataclass(frozen=True, slots=True)
class Exchange:
    """Bounded provider response or sanitized transport outcome."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


class Client:
    """Use one redirect-safe HTTP client and call-time Basic credentials."""

    def __init__(
        self, config: Config, credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("OpenSearch configuration and credential source are required")
        if config.timeout_seconds <= 0 or config.max_response_bytes <= 0 or config.max_document_bytes <= 0:
            raise ValueError("OpenSearch limits must be positive")
        self.cluster_url = validate_base_url(config.cluster_url)
        self.max_response_bytes = config.max_response_bytes
        self.max_document_bytes = config.max_document_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def index_document(self) -> "IndexDocumentOperation":
        """Bind the absolute document replacement Mutation."""
        return IndexDocumentOperation(self)

    def delete_document(self) -> "DeleteDocumentOperation":
        """Bind the stable-ID deletion Mutation."""
        return DeleteDocumentOperation(self)

    def get_document(self) -> "GetDocumentOperation":
        """Bind the document retrieval Query to this cluster."""
        return GetDocumentOperation(self)

    def search_documents(self) -> "SearchDocumentsOperation":
        """Bind the bounded document search Query."""
        return SearchDocumentsOperation(self)

    async def aclose(self) -> None:
        """Close the provider HTTP client after Worker shutdown."""
        await self.http_client.aclose()

    async def authorization(self, call: Call) -> str:
        """Build Basic authorization without returning credentials in failures."""
        return await self._resolve_authorization(call) or ""

    async def _resolve_authorization(self, call: Call) -> str | None:
        """Return None for a transient credential failure and "" for a terminal or invalid one."""
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            return "" if _is_terminal_credential_error(error) else None
        try:
            username, password = credentials.username, credentials.password.reveal()
        except AttributeError:
            return ""
        if not username or any(character in username for character in ":\r\n\x00"):
            return ""
        if not is_header_safe_credential(password):
            return ""
        try:
            pair = f"{username}:{password}".encode()
        except UnicodeEncodeError:
            return ""
        return "Basic " + base64.b64encode(pair).decode("ascii")

    async def request(self, request: httpx.Request) -> Exchange:
        """Read one bounded response and classify transport interruption."""
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                error = ""
            except BodyTooLargeError:
                body, error = b"", "too_large"
            except ProviderTransportError:
                body, error = b"", "read"
            return Exchange(response.status_code, body, retry_after, error)
        finally:
            await response.aclose()


class IndexDocumentOperation:
    """Fully replace one document under a stable caller-supplied ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("OpenSearch client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated indexing contract."""
        return INDEX_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: IndexDocumentInput) -> IdempotencyKey:
        """Use stable Dex call identity; absolute PUT makes repetition safe."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: IndexDocumentInput) -> MutationAttempt[IndexedDocument]:
        """Replace the source and retry unconfirmed responses with the same ID."""
        if (
            not _valid_index(input.index)
            or not _valid_document_id(input.document_id)
            or not isinstance(input.source, dict)
        ):
            return _index_failure(DEFECT, FailureKind.VALIDATION)
        source = json.dumps(input.source, ensure_ascii=False, separators=(",", ":")).encode()
        if len(source) > self.client.max_document_bytes:
            return _index_failure(DEFECT, FailureKind.VALIDATION)
        authorization = await self.client._resolve_authorization(call)
        if authorization is None:
            return MutationAttempt.retry(_failure("indexDocument", FailureKind.AVAILABILITY))
        if not authorization:
            return _index_failure(DEFECT, FailureKind.AUTHENTICATION)
        request = self.client.http_client.build_request(
            "PUT", _document_url(self.client.cluster_url, input.index, input.document_id),
            headers={"Accept": "application/json", "Content-Type": "application/json",
                     "Authorization": authorization}, content=source,
        )
        exchange = await self.client.request(request)
        retry = _document_retry(exchange, "indexDocument")
        if retry is not None:
            return retry
        if exchange.status in (200, 201):
            body = _parse_json(exchange.body)
            if not isinstance(body, dict) or body.get("_index") != input.index or \
                    body.get("_id") != input.document_id or body.get("result") not in ("created", "updated"):
                return _index_retry(FailureKind.PROTOCOL)
            return MutationAttempt.branch_result(
                INDEXED, IndexedDocument(input.index, input.document_id), Receipt()
            )
        if not _is_definite_refusal(exchange):
            kind = FailureKind.TRANSPORT if exchange.status in (401, 403) else FailureKind.AVAILABILITY
            return _index_retry(kind)
        return _index_failure(PROVIDER_REJECTED, _rejection_kind(exchange.status))


class DeleteDocumentOperation:
    """Ensure one stable document ID is absent."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("OpenSearch client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated deletion contract."""
        return DELETE_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteDocumentInput) -> IdempotencyKey:
        """Use stable Dex call identity; repeated DELETE is safe."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteDocumentInput) -> MutationAttempt[DeletedDocument]:
        """Classify a deleted or already absent document as one successful outcome."""
        if not _valid_index(input.index) or not _valid_document_id(input.document_id):
            return _delete_failure(DEFECT, FailureKind.VALIDATION)
        authorization = await self.client._resolve_authorization(call)
        if authorization is None:
            return MutationAttempt.retry(_failure("deleteDocument", FailureKind.AVAILABILITY))
        if not authorization:
            return _delete_failure(DEFECT, FailureKind.AUTHENTICATION)
        request = self.client.http_client.build_request(
            "DELETE", _document_url(self.client.cluster_url, input.index, input.document_id),
            headers={"Accept": "application/json", "Authorization": authorization},
        )
        exchange = await self.client.request(request)
        retry = _document_retry(exchange, "deleteDocument")
        if retry is not None:
            return retry
        if exchange.status in (200, 404):
            body = _parse_json(exchange.body)
            if not isinstance(body, dict):
                return _delete_retry(FailureKind.PROTOCOL)
            error = body.get("error")
            if (
                exchange.status == 404
                and isinstance(error, dict)
                and error.get("type") == "index_not_found_exception"
                and body.get("_id") in (None, "") and body.get("result") in (None, "")
            ):
                return _delete_failure(INDEX_NOT_FOUND, FailureKind.NOT_FOUND)
            if body.get("_index") != input.index or body.get("_id") != input.document_id or \
                    body.get("result") not in ("deleted", "not_found"):
                return _delete_retry(FailureKind.PROTOCOL)
            return MutationAttempt.branch_result(
                ABSENT,
                DeletedDocument(input.index, input.document_id, body["result"] == "deleted"),
                Receipt(),
            )
        if not _is_definite_refusal(exchange):
            kind = FailureKind.TRANSPORT if exchange.status in (401, 403) else FailureKind.AVAILABILITY
            return _delete_retry(kind)
        return _delete_failure(PROVIDER_REJECTED, _rejection_kind(exchange.status))


class GetDocumentOperation:
    """Retrieve the source and version of one document by its index and ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated retrieval contract."""
        return GET_DOCUMENT_DEFINITION

    async def invoke(self, call: Call, input: GetDocumentInput) -> QueryAttempt[RetrievedDocument]:
        """Read one document, with distinct branches for missing documents and missing indexes."""

        def failure(branch: str, kind: FailureKind, message: str) -> QueryAttempt[RetrievedDocument]:
            return QueryAttempt.branch_result(
                branch, RetrievedDocument(), Receipt(), Failure(kind, "opensearch", "getDocument", message)
            )

        def retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[RetrievedDocument]:
            return QueryAttempt.retry(Failure(kind, "opensearch", "getDocument", message), delay)

        if not _valid_index(input.index) or not _valid_document_id(input.document_id):
            return failure(DEFECT, FailureKind.VALIDATION, "index or document ID is invalid")
        authorization = await self.client._resolve_authorization(call)
        if authorization is None:
            return retry(FailureKind.AVAILABILITY, "OpenSearch credentials are temporarily unavailable")
        if not authorization:
            return failure(DEFECT, FailureKind.AUTHENTICATION, "OpenSearch credentials are invalid")
        request = self.client.http_client.build_request(
            "GET",
            _document_url(self.client.cluster_url, input.index, input.document_id),
            headers={"Accept": "application/json", "Authorization": authorization},
        )
        exchange = await self.client.request(request)
        if exchange.status == 429:
            return retry(FailureKind.RATE_LIMIT, "OpenSearch rate limited the request", exchange.retry_after)
        if exchange.status in (408, 409) or exchange.status >= 500:
            return retry(
                FailureKind.AVAILABILITY, "OpenSearch is temporarily unavailable", exchange.retry_after
            )
        if exchange.error == "too_large":
            return retry(
                FailureKind.RESPONSE_TOO_LARGE, "OpenSearch document response exceeded the configured limit"
            )
        if exchange.error:
            return retry(FailureKind.TRANSPORT, "OpenSearch document request failed")
        body = _parse_json(exchange.body)
        if exchange.status == 404:
            if isinstance(body, dict) and (body.get("found") is None or type(body["found"]) is bool):
                error = body.get("error")
                if isinstance(error, dict) and error.get("type") == "index_not_found_exception":
                    return failure(INDEX_NOT_FOUND, FailureKind.NOT_FOUND, "OpenSearch index was not found")
                if body.get("found") is False and (
                    error is None
                    or isinstance(error, dict)
                    and (error.get("type") is None or isinstance(error["type"], str))
                ):
                    return failure(NOT_FOUND, FailureKind.NOT_FOUND, "OpenSearch document was not found")
            return failure(
                INVALID_RESPONSE, FailureKind.PROTOCOL, "OpenSearch returned invalid missing-document data"
            )
        if exchange.status != 200:
            return failure(
                PROVIDER_REJECTED,
                _rejection_kind(exchange.status),
                f"OpenSearch rejected retrieval with HTTP {exchange.status}",
            )
        if (
            not isinstance(body, dict)
            or body.get("_index") != input.index
            or body.get("_id") != input.document_id
            or type(body.get("_version")) is not int
            or not 0 < body["_version"] <= (1 << 63) - 1
            or body.get("found") is not True
            or not isinstance(body.get("_source"), dict)
        ):
            return failure(
                INVALID_RESPONSE, FailureKind.PROTOCOL, "OpenSearch returned invalid document data"
            )
        value = RetrievedDocument(input.index, input.document_id, body["_source"], body["_version"])
        return QueryAttempt.branch_result(FOUND, value, Receipt(observed_at=datetime.now(UTC)))


class SearchDocumentsOperation:
    """Search one index with bounded Lucene query-string pagination."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("OpenSearch client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated search contract."""
        return SEARCH_DOCUMENTS_DEFINITION

    async def invoke(self, call: Call, input: SearchDocumentsInput) -> QueryAttempt[SearchPage]:
        """Reject partial results and retry timed-out or shard-failed searches."""
        size = input.size or 10
        if not _valid_index(input.index) or not input.query.strip() or len(input.query.encode()) > 4096 or \
                size < 1 or size > 100 or input.from_ < 0 or input.from_ + size > 10000:
            return _search_failure(DEFECT, FailureKind.VALIDATION)
        authorization = await self.client._resolve_authorization(call)
        if authorization is None:
            return _search_retry(FailureKind.AVAILABILITY)
        if not authorization:
            return _search_failure(DEFECT, FailureKind.AUTHENTICATION)
        query = urlencode({"q": input.query, "size": size, "from": input.from_,
                           "allow_partial_search_results": "false"})
        request = self.client.http_client.build_request(
            "GET", f"{self.client.cluster_url}/{input.index}/_search?{query}",
            headers={"Accept": "application/json", "Authorization": authorization},
        )
        exchange = await self.client.request(request)
        if exchange.error == "request":
            return _search_retry(FailureKind.AVAILABILITY)
        if exchange.status == 429:
            return _search_retry(FailureKind.RATE_LIMIT, exchange.retry_after)
        if exchange.status in (408, 409) or exchange.status >= 500:
            return _search_retry(FailureKind.AVAILABILITY, exchange.retry_after)
        if exchange.status == 404:
            return _search_failure(INDEX_NOT_FOUND, FailureKind.NOT_FOUND)
        if exchange.status != 200:
            return _search_failure(PROVIDER_REJECTED, _rejection_kind(exchange.status))
        if exchange.error == "too_large":
            return _search_failure(INVALID_RESPONSE, FailureKind.RESPONSE_TOO_LARGE)
        if exchange.error:
            return _search_retry(FailureKind.AVAILABILITY)
        body = _parse_json(exchange.body)
        if not isinstance(body, dict) or not isinstance(body.get("timed_out"), bool) or \
                not isinstance(body.get("_shards"), dict):
            return _search_failure(INVALID_RESPONSE, FailureKind.PROTOCOL)
        failed_shards = body["_shards"].get("failed")
        if failed_shards is not None and (
            type(failed_shards) is not int or not -(1 << 63) <= failed_shards < (1 << 63)
        ):
            return _search_failure(INVALID_RESPONSE, FailureKind.PROTOCOL)
        if body["timed_out"] or (failed_shards or 0) > 0:
            return _search_retry(FailureKind.AVAILABILITY)
        try:
            hits_root = body["hits"]
            total = hits_root["total"]
            hits = hits_root["hits"]
            if not isinstance(total, dict):
                raise ValueError("invalid total")
            count = total.get("value")
            if count is None:
                count = 0
            if type(count) is not int or not 0 <= count < (1 << 63) or \
                    total["relation"] not in ("eq", "gte") or not isinstance(hits, list):
                raise ValueError("invalid hits")
            parsed_hits = tuple(_decode_hit(hit) for hit in hits)
            return QueryAttempt.branch_result(
                FOUND, SearchPage(count, total["relation"], parsed_hits), Receipt()
            )
        except (KeyError, TypeError, ValueError):
            return _search_failure(INVALID_RESPONSE, FailureKind.PROTOCOL)


def _decode_hit(hit: Any) -> SearchHit:
    if (
        not isinstance(hit, dict)
        or not isinstance(hit.get("_index"), str)
        or not hit["_index"]
        or not isinstance(hit.get("_id"), str)
        or not hit["_id"]
        or "_source" not in hit
    ):
        raise ValueError("invalid hit")
    if hit.get("_score") is not None and type(hit["_score"]) not in (float, int):
        raise ValueError("invalid score")
    return SearchHit(hit["_index"], hit["_id"], hit.get("_score"), hit["_source"])


def _valid_index(index: str) -> bool:
    return bool(index and len(index) <= 255 and _INDEX.fullmatch(index) and index not in (".", ".."))


def _valid_document_id(document_id: str) -> bool:
    try:
        encoded = document_id.encode()
    except UnicodeEncodeError:
        return False
    return bool(document_id and len(encoded) <= 512 and not any(
        character in document_id for character in "\r\n\x00"
    ))


def _document_url(cluster_url: str, index: str, document_id: str) -> str:
    return cluster_url + "/" + index + "/_doc/" + quote(document_id, safe="$&+:=@")


def _parse_json(body: bytes) -> Any:
    try:
        return json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return None


def _rejection_kind(status: int) -> FailureKind:
    if status == 401:
        return FailureKind.AUTHENTICATION
    if status == 403:
        return FailureKind.AUTHORIZATION
    return FailureKind.PROVIDER_REJECTION


def _document_retry(exchange: Exchange, operation: str) -> MutationAttempt[Any] | None:
    if exchange.status == 429:
        return MutationAttempt.retry(_failure(operation, FailureKind.RATE_LIMIT), exchange.retry_after)
    if exchange.status in (408, 409) or exchange.status >= 500:
        return MutationAttempt.retry(_failure(operation, FailureKind.AVAILABILITY), exchange.retry_after)
    if exchange.error == "too_large":
        return MutationAttempt.retry(_failure(operation, FailureKind.RESPONSE_TOO_LARGE))
    if exchange.error:
        return MutationAttempt.retry(_failure(operation, FailureKind.TRANSPORT))
    return None


def _is_terminal_credential_error(error: Exception) -> bool:
    """Report a credential failure that no later attempt resolves without a person."""
    # The generated connection module imports this module, so its predicate loads lazily.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error,
        (
            ReauthorizationRequiredError,
            ObjectNotFoundError,
            ConnectionNotSelectedError,
            CredentialBrokerRejectedError,
        ),
    )


def _is_definite_refusal(exchange: Exchange) -> bool:
    if exchange.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    body = _parse_json(exchange.body)
    if (
        not isinstance(body, dict)
        or body.get("_id") not in (None, "")
        or body.get("result") not in (None, "")
    ):
        return False
    error = body.get("error")
    if isinstance(error, str):
        return bool(error.strip())
    if not isinstance(error, dict):
        return False
    kind, reason = error.get("type"), error.get("reason")
    if any(value is not None and not isinstance(value, str) for value in (kind, reason)):
        return False
    return bool((kind or "").strip() or (reason or "").strip())


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "opensearch", operation, "OpenSearch provider operation failed")


def _index_failure(branch: str, kind: FailureKind) -> MutationAttempt[IndexedDocument]:
    return MutationAttempt.branch_result(
        branch, IndexedDocument(), Receipt(), _failure("indexDocument", kind)
    )


def _index_retry(kind: FailureKind) -> MutationAttempt[IndexedDocument]:
    return MutationAttempt.retry(_failure("indexDocument", kind))


def _delete_failure(branch: str, kind: FailureKind) -> MutationAttempt[DeletedDocument]:
    return MutationAttempt.branch_result(
        branch, DeletedDocument(), Receipt(), _failure("deleteDocument", kind)
    )


def _delete_retry(kind: FailureKind) -> MutationAttempt[DeletedDocument]:
    return MutationAttempt.retry(_failure("deleteDocument", kind))


def _search_failure(branch: str, kind: FailureKind) -> QueryAttempt[SearchPage]:
    return QueryAttempt.branch_result(branch, SearchPage(), Receipt(), _failure("searchDocuments", kind))


def _search_retry(kind: FailureKind, after: float = 0) -> QueryAttempt[SearchPage]:
    return QueryAttempt.retry(_failure("searchDocuments", kind), after)
