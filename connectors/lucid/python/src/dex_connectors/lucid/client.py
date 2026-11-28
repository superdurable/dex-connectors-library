# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Lucid document-page reads with Go-compatible outcomes."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import unquote, unquote_plus, urlencode, urlsplit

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
    GET_DOCUMENT_DEFINITION,
    LIST_DOCUMENTS_DEFINITION,
    SEARCH_DOCUMENTS_DEFINITION,
)
from .models import (
    DocumentDetails,
    DocumentMetadata,
    DocumentsPage,
    GetDocumentInput,
    ListDocumentsInput,
    SearchDocumentsInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    link: str = ""
    error: str = ""


Output = TypeVar("Output")
_DOCUMENT_ID = re.compile(r"[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}")


def _terminal(
    operation: str, output: Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, output, Receipt(), Failure(kind, "lucid", operation, message))


def _exchange_failure(operation: str, output: Output, exchange: _Exchange) -> QueryAttempt[Output] | None:
    if exchange.error == "credential":
        return _terminal(
            operation,
            output,
            "defect",
            FailureKind.AUTHENTICATION,
            "Lucid credentials are unavailable or invalid",
        )
    if exchange.error == "request":
        return QueryAttempt.retry(
            Failure(FailureKind.TRANSPORT, "lucid", operation, "Lucid request failed"), 0
        )
    if exchange.status == 429 or exchange.status == 408 or exchange.status >= 500:
        kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
        return QueryAttempt.retry(
            Failure(kind, "lucid", operation, "Lucid is temporarily unavailable"), exchange.retry_after
        )
    if exchange.status != 200:
        branch = "notFound" if operation == "getDocument" and exchange.status == 404 else "providerRejected"
        return _terminal(
            operation,
            output,
            branch,
            FailureKind.PROVIDER_REJECTION,
            f"Lucid rejected HTTP {exchange.status}",
        )
    if exchange.error == "too_large":
        return _terminal(
            operation,
            output,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Lucid response exceeded the configured limit",
        )
    if exchange.error:
        return QueryAttempt.retry(
            Failure(FailureKind.TRANSPORT, "lucid", operation, "Lucid response was interrupted"), 0
        )
    return None


def _provider_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    return {key.lower(): field for key, field in pairs}


def _reject_nonfinite(token: str) -> None:
    raise ValueError("invalid JSON number")


def _document_json(body: bytes) -> Any:
    return json.loads(
        body.decode("utf-8", errors="replace"),
        object_pairs_hook=_provider_fields,
        parse_constant=_reject_nonfinite,
    )


def _valid_page_token(cursor: object) -> bool:
    return (
        isinstance(cursor, str)
        and not any(0xD800 <= ord(char) <= 0xDFFF for char in cursor)
        and len(cursor.encode("utf-8")) <= 2048
        and not any(ord(character) < 32 or 127 <= ord(character) <= 159 for character in cursor)
    )


def _next_page_token(link: str) -> str:
    if not link:
        return ""
    for segment in link.split(","):
        parts = [part.strip() for part in segment.split(";")]
        if len(parts) < 2:
            raise ValueError("invalid Link header")
        if not any(part in ('rel="next"', "rel=next") for part in parts[1:]):
            continue
        raw_url = parts[0]
        if not raw_url.startswith("<") or not raw_url.endswith(">"):
            raise ValueError("invalid next URL")
        target = raw_url[1:-1]
        if any(ord(char) < 32 or ord(char) == 127 for char in target):
            raise ValueError("invalid next URL")
        parsed = urlsplit(target)
        if (
            parsed.scheme != "https"
            or parsed.netloc.rsplit("@", 1)[-1] != "api.lucid.co"
            or unquote(parsed.path, errors="strict") not in ("/v1/documents/search", "/documents/search")
        ):
            raise ValueError("invalid next URL")
        tokens = []
        for pair in parsed.query.split("&"):
            if ";" in pair or re.search(r"%(?![0-9a-fA-F]{2})", pair):
                continue
            key, _, value = pair.partition("=")
            if unquote_plus(key, errors="replace") == "pageToken":
                tokens.append(unquote_plus(value, errors="strict"))
        if len(tokens) != 1 or not tokens[0] or not _valid_page_token(tokens[0]):
            raise ValueError("invalid next page token")
        return tokens[0]
    return ""


def _decode_page(body: bytes, link: str) -> DocumentsPage:
    raw = _document_json(body)
    if not isinstance(raw, list):
        raise ValueError("missing documents array")
    documents: list[DocumentMetadata] = []
    for document in raw:
        if (
            not isinstance(document, dict)
            or not isinstance(document.get("documentid"), str)
            or not document["documentid"]
            or not isinstance(document.get("title"), str)
            or not document["title"].strip(_GO_SPACE)
        ):
            raise ValueError("missing document identity or title")
        documents.append(DocumentMetadata(document["documentid"], document["title"]))
    return DocumentsPage(tuple(documents), _next_page_token(link))


class Client:
    """Resolve an API key per call and read selected document metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Lucid configuration and credential source are required")
        if (
            config.timeout_seconds < 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 0
        ):
            raise ValueError("Lucid request limits must be positive")
        self.base_url = validate_base_url(config.base_url or Config().base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes or Config().max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or Config().timeout_seconds
        )
        self._owns_client = http_client is None

    def list_documents(self) -> ListDocumentsOperation:
        """Bind the listDocuments Query to this client."""
        return ListDocumentsOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    def get_document(self) -> GetDocumentOperation:
        """Bind the document metadata Query."""
        return GetDocumentOperation(self)

    def search_documents(self) -> SearchDocumentsOperation:
        """Bind the keyword search Query."""
        return SearchDocumentsOperation(self)

    async def _request(self, call: Call, method: str, path: str, body: bytes | None = None) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.api_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(token):
            return _Exchange(error="credential")
        headers = {"Accept": "application/json", "Authorization": "Bearer " + token, "Lucid-Api-Version": "1"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, headers=headers, content=body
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
            return _Exchange(
                status=response.status_code,
                body=body,
                retry_after=retry_after,
                link=response.headers.get("Link", ""),
            )
        finally:
            await response.aclose()


class ListDocumentsOperation:
    """Read one document page and classify provider outcomes."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_DOCUMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListDocumentsInput) -> QueryAttempt[DocumentsPage]:
        """Classify document listing outcomes consistently with Go."""
        if not isinstance(input, ListDocumentsInput) or not _valid_page_token(input.page_token):
            return _terminal(
                "listDocuments",
                DocumentsPage(),
                "defect",
                FailureKind.VALIDATION,
                "Lucid page token is invalid",
            )
        return await _search_page(self.client, call, "listDocuments", input.page_token, None)


class SearchDocumentsOperation:
    """Read one page of non-trashed documents matching Lucid search keywords."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated search Query definition."""
        return SEARCH_DOCUMENTS_DEFINITION

    async def invoke(self, call: Call, input: SearchDocumentsInput) -> QueryAttempt[DocumentsPage]:
        """Validate the cursor and up to 400 Unicode characters before making the request."""
        keywords = (
            input.keywords.strip(_GO_SPACE)
            if isinstance(input, SearchDocumentsInput) and isinstance(input.keywords, str)
            else ""
        )
        if not keywords or len(keywords) > 400 or not _valid_page_token(input.page_token):
            return _terminal(
                "searchDocuments",
                DocumentsPage(),
                "defect",
                FailureKind.VALIDATION,
                "Lucid keywords or page token are invalid",
            )
        return await _search_page(self.client, call, "searchDocuments", input.page_token, keywords)


_GO_SPACE = (
    "\t\n\v\f\r \u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


async def _search_page(
    client: Client, call: Call, operation: str, page_token: str, keywords: str | None
) -> QueryAttempt[DocumentsPage]:
    query = {"pageSize": "200"}
    if page_token:
        query["pageToken"] = page_token
    payload: dict[str, bool | str] = {"excludeTrashed": True}
    if keywords is not None:
        payload["keywords"] = keywords
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
    exchange = await client._request(call, "POST", "/documents/search?" + urlencode(query), body)
    failure = _exchange_failure(operation, DocumentsPage(), exchange)
    if failure is not None:
        return failure
    try:
        page = _decode_page(exchange.body, exchange.link)
    except (ValueError, TypeError):
        return _terminal(
            operation,
            DocumentsPage(),
            "invalidResponse",
            FailureKind.PROTOCOL,
            "Lucid returned invalid document JSON or pagination",
        )
    return QueryAttempt.branch_result("listed", page, Receipt())


class GetDocumentOperation:
    """Read selected metadata for one Lucid document by UUID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated document lookup Query definition."""
        return GET_DOCUMENT_DEFINITION

    async def invoke(self, call: Call, input: GetDocumentInput) -> QueryAttempt[DocumentDetails]:
        """Check that Lucid returned the requested document and project its metadata."""
        if (
            not isinstance(input, GetDocumentInput)
            or not isinstance(input.id, str)
            or not _DOCUMENT_ID.fullmatch(input.id)
        ):
            return _terminal(
                "getDocument",
                DocumentDetails(),
                "defect",
                FailureKind.VALIDATION,
                "Document ID must be a UUID",
            )
        exchange = await self.client._request(call, "GET", "/documents/" + input.id)
        failure = _exchange_failure("getDocument", DocumentDetails(), exchange)
        if failure is not None:
            return failure
        try:
            doc = _document_json(exchange.body)
            if not isinstance(doc, dict):
                raise ValueError("missing document")
            identifier, title, product = doc.get("documentid"), doc.get("title"), doc.get("product")
            version, page_count, can_edit = doc.get("version"), doc.get("pagecount"), doc.get("canedit")
            version = 0 if version is None else version
            page_count = 0 if page_count is None else page_count
            can_edit = False if can_edit is None else can_edit
            if (
                not isinstance(identifier, str)
                or identifier.lower() != input.id.lower()
                or not isinstance(title, str)
                or not title.strip(_GO_SPACE)
                or product not in ("lucidchart", "lucidscale", "lucidspark")
                or type(can_edit) is not bool
                or type(version) is not int
                or not 0 <= version < 1 << 63
                or type(page_count) is not int
                or not 0 <= page_count < 1 << 63
            ):
                raise ValueError("invalid document metadata")
            details = DocumentDetails(identifier, title, product, version, page_count, can_edit)
        except (ValueError, TypeError):
            return _terminal(
                "getDocument",
                DocumentDetails(),
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Lucid returned invalid document metadata",
            )
        return QueryAttempt.branch_result("found", details, Receipt())
