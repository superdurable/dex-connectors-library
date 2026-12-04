# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Azure Blob operations signed with the account Shared Key."""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import format_datetime
from typing import TypeVar
from urllib.parse import parse_qsl, quote, urlencode
from xml.etree import ElementTree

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
    CREATE_CONTAINER_DEFINITION,
    DELETE_BLOB_DEFINITION,
    DELETE_CONTAINER_DEFINITION,
    GET_BLOB_DEFINITION,
    GET_CONTAINER_DEFINITION,
    LIST_BLOBS_DEFINITION,
    LIST_CONTAINERS_DEFINITION,
    PUT_BLOB_DEFINITION,
)
from .models import (
    BlobDeleteResult,
    BlobDownload,
    BlobsPage,
    BlobWriteResult,
    ContainerDeleteResult,
    ContainerProperties,
    ContainersPage,
    ContainerWriteResult,
    CreateContainerInput,
    DeleteBlobInput,
    DeleteContainerInput,
    GetBlobInput,
    GetContainerInput,
    ListBlobsInput,
    ListContainersInput,
    PutBlobInput,
)

_ACCOUNT_NAME = re.compile(r"^[a-z0-9]{3,24}$")
_CONTAINER_NAME = re.compile(r"^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$")
_STORAGE_VERSION = "2023-11-03"


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or local failure."""

    status: int = 0
    body: bytes = b""
    content_type: str = ""
    etag: str = ""
    retry_after: float = 0
    error: str = ""
    error_code: str = ""
    create_call_id: str = ""
    last_modified: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "microsoft-azure-blob", "getBlob", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[BlobDownload]:
    return QueryAttempt.branch_result(branch, BlobDownload(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[BlobDownload]:
    return QueryAttempt.retry(_failure(kind, message), delay)


class Client:
    """Resolve an Azure Storage account key and sign each storage request."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Azure Blob configuration and credential source are required")
        if (
            not _ACCOUNT_NAME.fullmatch(config.account_name)
            or config.timeout_seconds <= 0
            or config.max_response_bytes < 1
            or type(config.list_page_size) is not int
            or config.list_page_size < 1
        ):
            raise ValueError("Azure Blob account or request limits are invalid")
        endpoint = config.endpoint or f"https://{config.account_name}.blob.core.windows.net"
        self.endpoint = validate_base_url(endpoint).rstrip("/")
        self.account_name = config.account_name
        self.max_response_bytes = config.max_response_bytes
        self.list_page_size = config.list_page_size
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None
        self.now = now or (lambda: datetime.now(UTC))

    def get_blob(self) -> GetBlobOperation:
        """Bind the getBlob Query to this client."""
        return GetBlobOperation(self)

    def list_containers(self) -> ListContainersOperation:
        """List one bounded page of Azure Blob containers."""
        return ListContainersOperation(self)

    def get_container(self) -> GetContainerOperation:
        """Read ETag and modification time for an Azure Blob container."""
        return GetContainerOperation(self)

    def create_container(self) -> CreateContainerOperation:
        """Create a uniquely named Azure Blob container."""
        return CreateContainerOperation(self)

    def delete_container(self) -> DeleteContainerOperation:
        """Delete an Azure Blob container and its contents."""
        return DeleteContainerOperation(self)

    def list_blobs(self) -> ListBlobsOperation:
        """List one bounded page of blobs in an Azure container."""
        return ListBlobsOperation(self)

    def put_blob(self) -> PutBlobOperation:
        """Replace a block blob with the supplied base64 content."""
        return PutBlobOperation(self)

    def delete_blob(self) -> DeleteBlobOperation:
        """Delete an Azure blob and its snapshots."""
        return DeleteBlobOperation(self)

    async def aclose(self) -> None:
        """Close an owned transport after Worker shutdown."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _download_blob(self, call: Call, container: str, blob_name: str) -> _Exchange:
        return await self._request_storage(call, "GET", _blob_path(container, blob_name))

    async def _request_storage(
        self,
        call: Call,
        method: str,
        path: str,
        body: bytes | None = None,
        content_type: str = "",
        extra_headers: dict[str, str] | None = None,
    ) -> _Exchange:
        try:
            credentials = await self.credentials.resolve(call)
            account_key = credentials.account_key.reveal()
            signing_key = base64.b64decode(account_key, validate=True)
        except (ValueError, LookupError, OSError, AttributeError, binascii.Error):
            return _Exchange(error="credential")
        if not account_key or not signing_key or not is_header_safe_credential(account_key):
            return _Exchange(error="credential")
        url = self.endpoint + path
        timestamp = format_datetime(self.now().astimezone(UTC), usegmt=True)
        headers = {"x-ms-date": timestamp, "x-ms-version": _STORAGE_VERSION, **(extra_headers or {})}
        if content_type:
            headers["Content-Type"] = content_type
        try:
            request = self.http_client.build_request(method, url, headers=headers, content=body)
            wire_path, _, wire_query = request.url.raw_path.decode("ascii").partition("?")
            resource = f"/{self.account_name}{wire_path}"
            query: dict[str, list[str]] = {}
            for name, value in parse_qsl(wire_query, keep_blank_values=True):
                query.setdefault(name.lower(), []).append(value)
            resource += "".join(
                f"\n{name}:{','.join(sorted(values))}" for name, values in sorted(query.items())
            )
            signing_headers = "\n".join(
                f"{name}:{value}"
                for name, value in sorted(request.headers.items())
                if name.startswith("x-ms-")
            )
            content_length = str(len(body)) if body else ""
            signed_value = (
                f"{method}\n\n\n{content_length}\n\n{content_type}"
                + "\n" * 7
                + f"{signing_headers}\n{resource}"
            )
            signature = base64.b64encode(
                hmac.new(signing_key, signed_value.encode(), hashlib.sha256).digest()
            ).decode()
            request.headers["Authorization"] = f"SharedKey {self.account_name}:{signature}"
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), self.now())
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            if account_key.encode() in body:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="credential")
            return _Exchange(
                status=response.status_code,
                body=body,
                content_type=response.headers.get("Content-Type", ""),
                etag=response.headers.get("ETag", ""),
                retry_after=retry_after,
                error_code=response.headers.get("x-ms-error-code", ""),
                create_call_id=response.headers.get("x-ms-meta-dex_create_call_id", ""),
                last_modified=response.headers.get("Last-Modified", ""),
            )
        finally:
            await response.aclose()


class GetBlobOperation:
    """Download one bounded Azure Storage blob."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_BLOB_DEFINITION

    async def invoke(self, call: Call, input: GetBlobInput) -> QueryAttempt[BlobDownload]:
        """Classify provider outcomes and encode complete blob bytes as base64."""
        if (
            not isinstance(input, GetBlobInput)
            or not isinstance(input.container, str)
            or not _CONTAINER_NAME.fullmatch(input.container)
            or "--" in input.container
            or not _valid_blob_name(input.blob_name)
        ):
            return _branch("defect", FailureKind.VALIDATION, "Azure Blob container or blob name is invalid")
        exchange = await self.client._download_blob(call, input.container, input.blob_name)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Azure Blob account key is unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Azure Blob request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Azure Blob rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Azure Blob is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404:
            return QueryAttempt.branch_result("missing", BlobDownload(), Receipt())
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Azure Blob rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Azure Blob body exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Azure Blob response was interrupted")
        if not _safe_header(exchange.content_type) or not _safe_header(exchange.etag):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Azure Blob returned invalid response headers"
            )
        return QueryAttempt.branch_result(
            "downloaded",
            BlobDownload(base64.b64encode(exchange.body).decode(), exchange.content_type, exchange.etag),
            Receipt(),
        )


def _valid_blob_name(name: object) -> bool:
    return (
        isinstance(name, str)
        and bool(name)
        and _bounded_text(name, 1024)
        and all(part not in ("", ".", "..") for part in name.split("/"))
    )


def _safe_header(value: str) -> bool:
    return _bounded_text(value, 255)


class ListContainersOperation:
    """List one bounded page of Azure Blob containers."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_CONTAINERS_DEFINITION

    async def invoke(self, call: Call, input: ListContainersInput) -> QueryAttempt[ContainersPage]:
        """List one bounded page of Azure Blob containers."""
        return await _list_containers(self._client, call, input)


class GetContainerOperation:
    """Read ETag and modification time for an Azure Blob container."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return GET_CONTAINER_DEFINITION

    async def invoke(self, call: Call, input: GetContainerInput) -> QueryAttempt[ContainerProperties]:
        """Read ETag and modification time for an Azure Blob container."""
        return await _get_container(self._client, call, input)


class CreateContainerOperation:
    """Create a uniquely named Azure Blob container."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return CREATE_CONTAINER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateContainerInput) -> IdempotencyKey:
        """Return the stable Dex call ID used to correlate retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateContainerInput) -> MutationAttempt[ContainerWriteResult]:
        """Create a uniquely named Azure Blob container."""
        return await _create_container(self._client, call, input)


class DeleteContainerOperation:
    """Delete an Azure Blob container and its contents."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_CONTAINER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteContainerInput) -> IdempotencyKey:
        """Return the stable Dex call ID used to correlate retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteContainerInput) -> MutationAttempt[ContainerDeleteResult]:
        """Delete an Azure Blob container and its contents."""
        return await _delete_container(self._client, call, input)


class ListBlobsOperation:
    """List one bounded page of blobs in an Azure container."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_BLOBS_DEFINITION

    async def invoke(self, call: Call, input: ListBlobsInput) -> QueryAttempt[BlobsPage]:
        """List one bounded page of blobs in an Azure container."""
        return await _list_blobs(self._client, call, input)


class PutBlobOperation:
    """Replace a block blob with the supplied base64 content."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return PUT_BLOB_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PutBlobInput) -> IdempotencyKey:
        """Return the stable Dex call ID used to correlate retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PutBlobInput) -> MutationAttempt[BlobWriteResult]:
        """Replace a block blob with the supplied base64 content."""
        return await _put_blob(self._client, call, input)


class DeleteBlobOperation:
    """Delete an Azure blob and its snapshots."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_BLOB_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteBlobInput) -> IdempotencyKey:
        """Return the stable Dex call ID used to correlate retries."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteBlobInput) -> MutationAttempt[BlobDeleteResult]:
        """Delete an Azure blob and its snapshots."""
        return await _delete_blob(self._client, call, input)


Output = TypeVar("Output")


async def _list_containers(
    client: Client, call: Call, input: ListContainersInput
) -> QueryAttempt[ContainersPage]:
    return await _list_names(
        client,
        call,
        "",
        input.prefix,
        input.marker,
        "listContainers",
        ContainersPage(),
        ContainersPage,
    )


async def _list_blobs(client: Client, call: Call, input: ListBlobsInput) -> QueryAttempt[BlobsPage]:
    if not _valid_container(input.container):
        return _query_branch(
            "listBlobs", "defect", BlobsPage(), FailureKind.VALIDATION, "container name is invalid"
        )
    return await _list_names(
        client,
        call,
        input.container,
        input.prefix,
        input.marker,
        "listBlobs",
        BlobsPage(),
        BlobsPage,
    )


async def _list_names(
    client: Client,
    call: Call,
    container: str,
    prefix: str,
    marker: str,
    operation: str,
    empty: Output,
    make_page: Callable[[tuple[str, ...], str], Output],
) -> QueryAttempt[Output]:
    if not _bounded_text(prefix, 1024 if container else 63) or not _bounded_text(marker, 4096):
        return _query_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "list prefix or marker is invalid"
        )
    query = {"comp": "list", "maxresults": str(client.list_page_size)}
    if container:
        query["restype"] = "container"
    if prefix:
        query["prefix"] = prefix
    if marker:
        query["marker"] = marker
    response = await client._request_storage(call, "GET", f"/{container}?{urlencode(sorted(query.items()))}")
    if response.error == "credential":
        return _query_branch(
            operation, "defect", empty, FailureKind.AUTHENTICATION, "Azure Blob account key is unavailable"
        )
    if _should_retry(response):
        return QueryAttempt.retry(
            _storage_failure(operation, _retry_kind(response), "Azure Blob list is temporarily unavailable"),
            response.retry_after,
        )
    if container and response.status == 404:
        return QueryAttempt.branch_result("missing", empty, Receipt())
    if response.status != 200:
        return _query_branch(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Azure Blob rejected HTTP {response.status}",
        )
    if response.error:
        return _query_branch(
            operation,
            "invalidResponse",
            empty,
            FailureKind.RESPONSE_TOO_LARGE,
            "Azure Blob listing exceeded the configured limit",
        )
    page = _decode_names(response.body, client.list_page_size, bool(container))
    if page is None:
        return _query_branch(
            operation,
            "invalidResponse",
            empty,
            FailureKind.PROTOCOL,
            "Azure Blob returned an invalid listing",
        )
    return QueryAttempt.branch_result("listed", make_page(*page), Receipt())


async def _get_container(
    client: Client, call: Call, input: GetContainerInput
) -> QueryAttempt[ContainerProperties]:
    operation = "getContainer"
    empty = ContainerProperties()
    if not _valid_container(input.container):
        return _query_branch(operation, "defect", empty, FailureKind.VALIDATION, "container name is invalid")
    response = await client._request_storage(call, "HEAD", _container_path(input.container))
    if response.error == "credential":
        return _query_branch(
            operation, "defect", empty, FailureKind.AUTHENTICATION, "Azure Blob account key is unavailable"
        )
    if _should_retry(response):
        return QueryAttempt.retry(
            _storage_failure(
                operation, _retry_kind(response), "Azure container lookup is temporarily unavailable"
            ),
            response.retry_after,
        )
    if response.status == 404:
        return QueryAttempt.branch_result("missing", empty, Receipt())
    if response.status != 200:
        return _query_branch(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Azure Blob rejected HTTP {response.status}",
        )
    if (
        response.error
        or not response.etag
        or not _safe_header(response.etag)
        or not _is_http_date(response.last_modified)
    ):
        return _query_branch(
            operation,
            "invalidResponse",
            empty,
            FailureKind.PROTOCOL,
            "Azure Blob returned invalid container metadata",
        )
    return QueryAttempt.branch_result(
        "found", ContainerProperties(response.etag, response.last_modified), Receipt()
    )


async def _create_container(
    client: Client, call: Call, input: CreateContainerInput
) -> MutationAttempt[ContainerWriteResult]:
    operation = "createContainer"
    empty = ContainerWriteResult()
    if not _valid_container(input.container):
        return _write_branch(operation, "defect", empty, FailureKind.VALIDATION, "container name is invalid")
    path = _container_path(input.container)
    response = await client._request_storage(
        call,
        "PUT",
        path,
        extra_headers={"x-ms-meta-dex_create_call_id": str(call.id)},
    )
    outcome = _write_failure(response, operation, empty)
    if outcome is not None:
        return outcome
    if response.status == 409 and response.error_code == "ContainerAlreadyExists" and not response.error:
        properties = await client._request_storage(call, "HEAD", path)
        if properties.status == 200 and not properties.error and properties.create_call_id == str(call.id):
            return MutationAttempt.branch_result("created", ContainerWriteResult(input.container), Receipt())
        if properties.status != 200 or properties.error or not _safe_header(properties.create_call_id):
            return _write_retry(
                operation,
                _retry_kind(properties),
                "Azure container ownership could not be confirmed",
                properties.retry_after,
            )
        return _write_branch(
            operation, "alreadyExists", empty, FailureKind.CONFLICT, "Azure Blob container already exists"
        )
    if response.status != 201:
        return _write_refusal(response, operation, empty)
    if response.error:
        return _write_retry(operation, FailureKind.PROTOCOL, "Azure Blob container response is unreadable")
    return MutationAttempt.branch_result("created", ContainerWriteResult(input.container), Receipt())


async def _delete_container(
    client: Client, call: Call, input: DeleteContainerInput
) -> MutationAttempt[ContainerDeleteResult]:
    operation = "deleteContainer"
    if not _valid_container(input.container):
        return _write_branch(
            operation, "defect", ContainerDeleteResult(), FailureKind.VALIDATION, "container name is invalid"
        )
    response = await client._request_storage(call, "DELETE", _container_path(input.container))
    return _delete_result(response, operation, ContainerDeleteResult(), ContainerDeleteResult(True))


async def _put_blob(client: Client, call: Call, input: PutBlobInput) -> MutationAttempt[BlobWriteResult]:
    operation = "putBlob"
    empty = BlobWriteResult()
    if (
        not _valid_container(input.container)
        or not _valid_blob_name(input.blob_name)
        or not input.data_base64
        or not _safe_header(input.content_type)
        or "/" not in input.content_type
    ):
        return _write_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "blob write input is invalid"
        )
    body = _strict_base64(input.data_base64, client.max_response_bytes)
    if body is None:
        return _write_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "blob body is invalid or too large"
        )
    response = await client._request_storage(
        call,
        "PUT",
        _blob_path(input.container, input.blob_name),
        body,
        input.content_type,
        {"x-ms-blob-type": "BlockBlob"},
    )
    outcome = _write_failure(response, operation, empty)
    if outcome is not None:
        return outcome
    if response.status != 201:
        return _write_refusal(response, operation, empty)
    if response.error or not response.etag or not _safe_header(response.etag):
        return _write_retry(operation, FailureKind.PROTOCOL, "Azure Blob returned invalid write metadata")
    return MutationAttempt.branch_result("stored", BlobWriteResult(response.etag), Receipt())


async def _delete_blob(
    client: Client, call: Call, input: DeleteBlobInput
) -> MutationAttempt[BlobDeleteResult]:
    operation = "deleteBlob"
    if not _valid_container(input.container) or not _valid_blob_name(input.blob_name):
        return _write_branch(
            operation, "defect", BlobDeleteResult(), FailureKind.VALIDATION, "blob identity is invalid"
        )
    response = await client._request_storage(
        call,
        "DELETE",
        _blob_path(input.container, input.blob_name),
        extra_headers={"x-ms-delete-snapshots": "include"},
    )
    return _delete_result(response, operation, BlobDeleteResult(), BlobDeleteResult(True))


def _delete_result(
    response: _Exchange, operation: str, empty: Output, success: Output
) -> MutationAttempt[Output]:
    outcome = _write_failure(response, operation, empty)
    if outcome is not None:
        return outcome
    if response.status in (202, 404):
        return MutationAttempt.branch_result("deleted", success, Receipt())
    return _write_refusal(response, operation, empty)


def _write_failure(response: _Exchange, operation: str, empty: Output) -> MutationAttempt[Output] | None:
    if response.error == "credential":
        return _write_branch(
            operation, "defect", empty, FailureKind.AUTHENTICATION, "Azure Blob account key is unavailable"
        )
    if _should_retry(response):
        return _write_retry(
            operation,
            _retry_kind(response),
            "Azure Blob write is temporarily unavailable",
            response.retry_after,
        )
    return None


def _write_refusal(response: _Exchange, operation: str, empty: Output) -> MutationAttempt[Output]:
    if (
        response.error
        or not response.error_code
        or response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422)
    ):
        return _write_retry(operation, _retry_kind(response), "Azure Blob write outcome is unknown")
    return _write_branch(
        operation,
        "providerRejected",
        empty,
        FailureKind.PROVIDER_REJECTION,
        f"Azure Blob rejected HTTP {response.status}",
    )


def _should_retry(response: _Exchange) -> bool:
    return response.error == "request" or response.status in (408, 429) or response.status >= 500


def _retry_kind(response: _Exchange) -> FailureKind:
    if response.status == 429:
        return FailureKind.RATE_LIMIT
    if response.status >= 500:
        return FailureKind.AVAILABILITY
    return FailureKind.TRANSPORT


def _storage_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "microsoft-azure-blob", operation, message)


def _query_branch(
    operation: str, branch: str, empty: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _storage_failure(operation, kind, message))


def _write_branch(
    operation: str, branch: str, empty: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _storage_failure(operation, kind, message))


def _write_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_storage_failure(operation, kind, message), delay)


def _decode_names(body: bytes, page_size: int, is_blob_list: bool) -> tuple[tuple[str, ...], str] | None:
    try:
        source = body.decode("utf-8")
        if "<!DOCTYPE" in source:
            return None
        root = ElementTree.fromstring(source)
    except (UnicodeError, ElementTree.ParseError, ValueError):
        return None
    if root.tag.rsplit("}", 1)[-1] != "EnumerationResults":
        return None
    group, item = ("Blobs", "Blob") if is_blob_list else ("Containers", "Container")
    names = tuple(
        _xml_text(entry, "{*}Name") for entry in root.findall(f"{{*}}{group}/{{*}}{item}")
    )
    marker = _xml_text(root, "{*}NextMarker")
    is_name = _valid_blob_name if is_blob_list else _valid_container
    if len(names) > page_size or len(marker.encode()) > 4096 or not all(is_name(name) for name in names):
        return None
    return names, marker


def _xml_text(parent: ElementTree.Element, path: str) -> str:
    elements = parent.findall(path)
    if not elements:
        return ""
    element = elements[-1]
    return (element.text or "") + "".join(child.tail or "" for child in element)


def _bounded_text(value: str, maximum: int) -> bool:
    try:
        return len(value.encode()) <= maximum and not any(
            character in value for character in ("\x00", "\r", "\n")
        )
    except UnicodeEncodeError:
        return False


def _valid_container(container: str) -> bool:
    return (
        isinstance(container, str)
        and _CONTAINER_NAME.fullmatch(container) is not None
        and "--" not in container
    )


def _container_path(container: str) -> str:
    return f"/{container}?restype=container"


def _blob_path(container: str, blob_name: str) -> str:
    return f"/{container}/{quote(blob_name, safe='/$&+:=@')}"


def _is_http_date(value: str) -> bool:
    if not _safe_header(value) or not re.fullmatch(
        r"[A-Z][a-z]{2}, \d{2} [A-Z][a-z]{2} \d{4} \d{2}:\d{2}:\d{2} GMT", value
    ):
        return False
    try:
        datetime.strptime(value, "%a, %d %b %Y %H:%M:%S GMT")
    except ValueError:
        return False
    return True


def _strict_base64(value: str, limit: int) -> bytes | None:
    encoded = value.replace("\r", "").replace("\n", "")
    if len(encoded) > ((limit + 2) // 3) * 4:
        return None
    try:
        decoded = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        return None
    if len(decoded) > limit or base64.b64encode(decoded).decode("ascii") != encoded:
        return None
    return decoded
