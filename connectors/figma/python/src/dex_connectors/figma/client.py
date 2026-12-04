# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Figma provider reads and Go-compatible branch classification."""

import json
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from decimal import Decimal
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
from ._generated.definitions import (
    GET_FILE_COMMENTS_DEFINITION as GET_FILE_COMMENTS_DEFINITION,
)
from ._generated.definitions import (
    GET_FILE_COMMENTS_OPERATION_ID as GET_FILE_COMMENTS_OPERATION_ID,
)
from ._generated.definitions import (
    GET_FILE_DEFINITION as GET_FILE_DEFINITION,
)
from ._generated.definitions import GET_FILE_NODES_DEFINITION as GET_FILE_NODES_DEFINITION
from ._generated.definitions import GET_FILE_NODES_OPERATION_ID
from ._generated.definitions import (
    GET_FILE_OPERATION_ID as GET_FILE_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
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
    File,
    FileComment,
    FileComments,
    FileNode,
    FileNodes,
    GetFileCommentsInput,
    GetFileInput,
    GetFileNodesInput,
)

_DEFAULT_BASE_URL = "https://api.figma.com/v1"
_DEFAULT_TIMEOUT_SECONDS = 30
_DEFAULT_MAX_RESPONSE_BYTES = 8_388_608
_SAFE_KEY = re.compile(r"[A-Za-z0-9_-]{1,128}")

_NODE_ID = re.compile(r"[0-9]+:[0-9]+")

Output = TypeVar("Output")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Figma configuration is required")
        if credentials is None:
            raise ValueError("Figma credential source is required")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Figma timeout and max response bytes must be positive")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def get_file(self) -> "GetFileOperation":
        """Bind the file Query to this client."""
        return GetFileOperation(self)

    def get_file_comments(self) -> "GetFileCommentsOperation":
        """Bind the file comments Query to this client."""
        return GetFileCommentsOperation(self)

    def get_file_nodes(self) -> "GetFileNodesOperation":
        """Bind the selected nodes query to this client."""
        return GetFileNodesOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def invoke_get(
        self,
        call: Call,
        operation: str,
        path: str,
        empty: Output,
        success: str,
        not_found: str,
        decode: Callable[[Any], Output],
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go invokeGet helper."""
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        key = credentials.api_key.reveal()
        if not key or not is_header_safe_credential(key):
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are invalid"
            )
        headers = {
            "Accept": "application/json",
            "X-Figma-Token": key,
        }
        try:
            request = self.http_client.build_request("GET", self.base_url + path, headers=headers)
        except (httpx.HTTPError, ValueError):
            return _failed(operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "request cannot be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _retry(operation, FailureKind.AVAILABILITY, "provider request failed", 0)
        try:
            status = response.status_code
            if status != 200:
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                if status == 429:
                    return _retry(operation, FailureKind.RATE_LIMIT, "provider rate limit", retry_after)
                if status in (408, 409) or status >= 500:
                    return _retry(
                        operation, FailureKind.AVAILABILITY, "provider temporarily unavailable", retry_after
                    )
                if status == 404 and not_found != PROVIDER_REJECTED:
                    return _failed(
                        operation, not_found, empty, FailureKind.NOT_FOUND, "provider resource was not found"
                    )
                if status == 401:
                    return _failed(
                        operation,
                        PROVIDER_REJECTED,
                        empty,
                        FailureKind.AUTHENTICATION,
                        "provider rejected the API key",
                    )
                if status == 403:
                    return _failed(
                        operation,
                        PROVIDER_REJECTED,
                        empty,
                        FailureKind.AUTHORIZATION,
                        "provider denied the request",
                    )
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted", 0)
            if _contains_access_token(body, key):
                return _failed(
                    operation,
                    DEFECT,
                    empty,
                    FailureKind.AUTHENTICATION,
                    "provider returned the connection API key",
                )
            try:
                value = decode(json.loads(body, parse_float=Decimal, parse_int=Decimal))
            except _UnencodableDocumentNumber as error:
                return _failed(operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, str(error))
            except (ValueError, TypeError, UnicodeDecodeError):
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.PROTOCOL,
                    "provider returned unusable JSON",
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


class GetFileOperation:
    """Read one Figma file document by key."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Figma client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_FILE_DEFINITION

    async def invoke(self, call: Call, input: GetFileInput) -> QueryAttempt[File]:
        """Validate the file key, read once, then select a branch or safe retry."""
        operation = GET_FILE_OPERATION_ID
        if not _is_safe_key(input, GetFileInput):
            return _failed(operation, DEFECT, File(), FailureKind.VALIDATION, "fileKey is invalid")
        return await self.client.invoke_get(
            call, operation, "/files/" + input.file_key, File(), FOUND, NOT_FOUND, _decode_file
        )


class GetFileCommentsOperation:
    """Read the comments on one Figma file."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Figma client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_FILE_COMMENTS_DEFINITION

    async def invoke(self, call: Call, input: GetFileCommentsInput) -> QueryAttempt[FileComments]:
        """Validate the file key, read once, then select a branch or safe retry."""
        operation = GET_FILE_COMMENTS_OPERATION_ID
        if not _is_safe_key(input, GetFileCommentsInput):
            return _failed(operation, DEFECT, FileComments(), FailureKind.VALIDATION, "fileKey is invalid")
        return await self.client.invoke_get(
            call,
            operation,
            "/files/" + input.file_key + "/comments",
            FileComments(),
            LISTED,
            NOT_FOUND,
            _decode_file_comments,
        )


class GetFileNodesOperation:
    """Read selected document subtrees in one bounded request."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the selected nodes query contract."""
        return GET_FILE_NODES_DEFINITION

    async def invoke(self, call: Call, input: GetFileNodesInput) -> QueryAttempt[FileNodes]:
        """Read between one and one hundred selected nodes."""
        operation = GET_FILE_NODES_OPERATION_ID
        empty = FileNodes(nodes={})
        if not _is_safe_key(input, GetFileNodesInput) or not input.node_ids or len(input.node_ids) > 100:
            return _failed(operation, DEFECT, empty, FailureKind.VALIDATION, "fileKey or nodeIds is invalid")
        if not all(isinstance(node, str) and _NODE_ID.fullmatch(node) for node in input.node_ids):
            return _failed(operation, DEFECT, empty, FailureKind.VALIDATION, "nodeIds contains an invalid ID")
        query = urlencode({"ids": ",".join(input.node_ids)})
        return await self.client.invoke_get(
            call,
            operation,
            f"/files/{input.file_key}/nodes?{query}",
            empty,
            FOUND,
            NOT_FOUND,
            _decode_file_nodes,
        )


def _provider_fields(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError
    return {name.lower(): field for name, field in value.items()}


def _decode_file_nodes(value: Any) -> FileNodes:
    value = _provider_fields(value)
    if not _string(value, "name") or not isinstance(value.get("nodes"), dict):
        raise ValueError
    nodes = {}
    for node_id, node in value["nodes"].items():
        node = _provider_fields(node)
        if not _NODE_ID.fullmatch(node_id) or node.get("document") is None:
            raise ValueError
        nodes[node_id] = FileNode(
            _encode_exact_document_numbers(node["document"], f"nodes.{node_id}.document")
        )
    return FileNodes(value["name"], _string(value, "lastmodified"), nodes)


def _is_safe_key(
    input: object, input_type: type[GetFileInput] | type[GetFileCommentsInput] | type[GetFileNodesInput]
) -> bool:
    file_key = getattr(input, "file_key", None)
    return (
        isinstance(input, input_type)
        and isinstance(file_key, str)
        and _SAFE_KEY.fullmatch(file_key) is not None
    )


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _decode_file(document: Any) -> File:
    document = _provider_fields(document)
    document_tree = document.get("document")
    file = File(
        _string(document, "name"),
        _string(document, "lastmodified"),
        _encode_exact_document_numbers(document_tree, "document"),
    )
    if not file.name or file.document is None:
        raise ValueError
    return file


class _UnencodableDocumentNumber(ValueError):
    """Identify a provider number that Dex JSON encoding would change."""


def _encode_exact_document_numbers(value: Any, field: str) -> Any:
    if isinstance(value, dict):
        return {key: _encode_exact_document_numbers(child, f"{field}.{key}") for key, child in value.items()}
    if isinstance(value, list):
        return [
            _encode_exact_document_numbers(child, f"{field}[{index}]") for index, child in enumerate(value)
        ]
    if isinstance(value, Decimal):
        try:
            if value == value.to_integral_value():
                max_integer_digits = sys.get_int_max_str_digits()
                if max_integer_digits and value.adjusted() >= max_integer_digits:
                    raise ValueError
                converted: int | float = int(value)
            else:
                converted = float(value)
                if Decimal(str(converted)) != value:
                    raise ValueError
            json.dumps(converted, allow_nan=False)
        except (OverflowError, ValueError):
            raise _UnencodableDocumentNumber(
                f"provider number at {field} cannot be encoded exactly"
            ) from None
        return converted
    return value


def _decode_file_comments(document: Any) -> FileComments:
    document = _provider_fields(document)
    if not isinstance(document.get("comments"), list):
        raise ValueError
    comments = []
    for comment in document["comments"]:
        comment = {} if comment is None else _provider_fields(comment)
        comments.append(FileComment(_string(comment, "id"), _string(comment, "message")))
    return FileComments(tuple(comments))


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _contains_access_token(body: bytes, token: str) -> bool:
    if token.encode() in body:
        return True
    if b"\\" not in body:
        return False
    text = body.decode("utf-8", errors="replace")
    decoder = json.JSONDecoder()
    position = text.find('"')
    while position >= 0:
        try:
            field, end = decoder.raw_decode(text, position)
        except ValueError:
            return False
        if token in field:
            return True
        position = text.find('"', end)
    return False


Config.__doc__ = "Figma HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Figma personal access token, resolved anew for every provider attempt."
