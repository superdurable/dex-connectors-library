# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Signed Amazon DynamoDB item reads with Go-compatible outcomes."""

from __future__ import annotations

import base64
import binascii
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeGuard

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
    DELETE_ITEM_DEFINITION,
    GET_ITEM_DEFINITION,
    PUT_ITEM_DEFINITION,
    SCAN_ITEMS_DEFINITION,
    UPDATE_ITEM_DEFINITION,
)
from .models import (
    DeleteItemInput,
    GetItemInput,
    ItemPage,
    ItemResult,
    ItemWriteResult,
    PutItemInput,
    ScanItemsInput,
    UpdateItemInput,
)
from .sigv4 import sign_headers

_TABLE_NAME = re.compile(r"^[A-Za-z0-9_.-]{3,255}$")
_NUMBER = re.compile(r"^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?$")
_REGION = re.compile(r"^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$")


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or local failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amazon-dynamodb", "getItem", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[ItemResult]:
    return QueryAttempt.branch_result(branch, ItemResult(item={}), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[ItemResult]:
    return QueryAttempt.retry(_failure(kind, message), delay)


class Client:
    """Resolve AWS credentials and sign each DynamoDB request."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("DynamoDB configuration and credential source are required")
        if (
            not _REGION.fullmatch(config.region)
            or config.timeout_seconds <= 0
            or config.max_response_bytes < 1
        ):
            raise ValueError("DynamoDB Region or request limits are invalid")
        endpoint = config.endpoint or f"https://dynamodb.{config.region}.amazonaws.com"
        self.endpoint = validate_base_url(endpoint).rstrip("/")
        self.region = config.region
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None
        self.now = now or (lambda: datetime.now(UTC))

    def get_item(self) -> GetItemOperation:
        """Bind the getItem Query to this client."""
        return GetItemOperation(self)

    def put_item(self) -> PutItemOperation:
        """Bind the complete replacement Mutation."""
        return PutItemOperation(self)

    def update_item(self) -> UpdateItemOperation:
        """Bind the absolute update Mutation."""
        return UpdateItemOperation(self)

    def delete_item(self) -> DeleteItemOperation:
        """Bind the repeat-safe delete Mutation."""
        return DeleteItemOperation(self)

    def scan_items(self) -> ScanItemsOperation:
        """Bind the bounded scan Query."""
        return ScanItemsOperation(self)

    async def aclose(self) -> None:
        """Close an owned transport after Worker shutdown."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _send(self, call: Call, target: str, body: bytes) -> _Exchange:
        try:
            credentials = await self.credentials.resolve(call)
            access_key = credentials.access_key_id.reveal()
            secret_key = credentials.secret_access_key.reveal()
            session_token = credentials.session_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not all((is_header_safe_credential(access_key), is_header_safe_credential(secret_key))) or (
            session_token and not is_header_safe_credential(session_token)
        ):
            return _Exchange(error="credential")
        url = self.endpoint + "/"
        headers = sign_headers(
            method="POST",
            url=url,
            headers={
                "Content-Type": "application/x-amz-json-1.0",
                "X-Amz-Target": f"DynamoDB_20120810.{target}",
            },
            body=body,
            access_key_id=access_key,
            secret_access_key=secret_key,
            session_token=session_token,
            region=self.region,
            service="dynamodb",
            signing_time=self.now(),
        )
        try:
            request = self.http_client.build_request("POST", url, headers=headers, content=body)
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
            if any(secret.encode() in body for secret in (access_key, secret_key, session_token) if secret):
                return _Exchange(status=response.status_code, retry_after=retry_after, error="credential")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetItemOperation:
    """Read one item by its complete primary key."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_ITEM_DEFINITION

    async def invoke(self, call: Call, input: GetItemInput) -> QueryAttempt[ItemResult]:
        """Classify signed provider outcomes and bounded metadata."""
        if (
            not isinstance(input, GetItemInput)
            or not isinstance(input.table_name, str)
            or not _TABLE_NAME.fullmatch(input.table_name)
            or not _valid_key(input.key)
        ):
            return _branch("defect", FailureKind.VALIDATION, "DynamoDB table or key is invalid")
        assert input.key is not None
        body = json.dumps(
            {
                "TableName": input.table_name,
                "Key": {name: input.key[name] for name in sorted(input.key)},
                "ConsistentRead": input.consistent_read,
            },
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode()
        exchange = await self.client._send(call, "GetItem", body)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "DynamoDB credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "DynamoDB request failed")
        if exchange.status == 429 or (exchange.status != 200 and _is_throttled(exchange.body)):
            return _retry(FailureKind.RATE_LIMIT, "DynamoDB rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "DynamoDB is temporarily unavailable", exchange.retry_after
            )
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"DynamoDB rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "DynamoDB response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "DynamoDB response was interrupted")
        try:
            document = json.loads(exchange.body)
        except (ValueError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "DynamoDB returned invalid item JSON")
        if not isinstance(document, dict):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "DynamoDB returned invalid item JSON")
        item = document.get("Item")
        if item is None or item == {}:
            return QueryAttempt.branch_result("missing", ItemResult(item={}), Receipt())
        if not isinstance(item, dict) or any(
            not isinstance(name, str) or not name or not isinstance(value, dict) or len(value) != 1
            for name, value in item.items()
        ):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "DynamoDB returned invalid item JSON")
        return QueryAttempt.branch_result("found", ItemResult(True, item), Receipt())


def _valid_key(key: object) -> bool:
    if not isinstance(key, dict) or len(key) not in (1, 2):
        return False
    for name, attribute in key.items():
        if (
            not isinstance(name, str)
            or not name
            or len(name.encode()) > 255
            or any(char in name for char in "\x00\r\n")
        ):
            return False
        if not isinstance(attribute, dict) or len(attribute) != 1:
            return False
        kind, value = next(iter(attribute.items()))
        if not isinstance(value, str) or not value:
            return False
        if kind == "N" and not _NUMBER.fullmatch(value):
            return False
        if kind == "B":
            try:
                base64.b64decode(value, validate=True)
            except (ValueError, binascii.Error):
                return False
        elif kind not in ("S", "N"):
            return False
    return True


def _is_throttled(body: bytes) -> bool:
    try:
        document = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return False
    raw_code = document.get("__type", "") if isinstance(document, dict) else ""
    code = raw_code.rsplit("#", 1)[-1] if isinstance(raw_code, str) else ""
    return code in {
        "ProvisionedThroughputExceededException",
        "ThrottlingException",
        "RequestLimitExceeded",
        "TransactionConflictException",
    }


class PutItemOperation:
    """Replace a complete item including its primary key."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated replacement contract."""
        return PUT_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PutItemInput) -> IdempotencyKey:
        """Correlate repeat-safe replacements with the Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PutItemInput) -> MutationAttempt[ItemWriteResult]:
        """Replace the item using its supplied absolute values."""
        if not _TABLE_NAME.fullmatch(input.table_name) or not _valid_item(input.item):
            return _invalid_write("putItem", "DynamoDB table or item is invalid")
        return await _write_item(
            self.client,
            call,
            "putItem",
            "PutItem",
            "written",
            {"TableName": input.table_name, "Item": dict(sorted(input.item.items()))},
        )


class UpdateItemOperation:
    """Set absolute non-key values using generated expression aliases."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated update contract."""
        return UPDATE_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateItemInput) -> IdempotencyKey:
        """Correlate repeat-safe updates with the Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateItemInput) -> MutationAttempt[ItemWriteResult]:
        """Update the supplied attributes without changing the key."""
        if (
            not _TABLE_NAME.fullmatch(input.table_name)
            or not _valid_key(input.key)
            or not _valid_item(input.attributes)
        ):
            return _invalid_write("updateItem", "DynamoDB table, key, or attributes are invalid")
        assert input.key is not None
        if input.key.keys() & input.attributes.keys():
            return _invalid_write("updateItem", "DynamoDB key attributes cannot be updated")
        names, values, assignments = {}, {}, []
        for index, name in enumerate(sorted(input.attributes)):
            name_alias, value_alias = f"#a{index}", f":v{index}"
            names[name_alias] = name
            values[value_alias] = input.attributes[name]
            assignments.append(f"{name_alias} = {value_alias}")
        return await _write_item(
            self.client,
            call,
            "updateItem",
            "UpdateItem",
            "updated",
            {
                "TableName": input.table_name,
                "Key": dict(sorted(input.key.items())),
                "UpdateExpression": "SET " + ", ".join(assignments),
                "ExpressionAttributeNames": dict(sorted(names.items())),
                "ExpressionAttributeValues": dict(sorted(values.items())),
            },
        )


class DeleteItemOperation:
    """Delete one item by its complete key."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated delete contract."""
        return DELETE_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteItemInput) -> IdempotencyKey:
        """Correlate repeat-safe deletions with the Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteItemInput) -> MutationAttempt[ItemWriteResult]:
        """Delete the item or retry a temporary response."""
        if not _TABLE_NAME.fullmatch(input.table_name) or not _valid_key(input.key):
            return _invalid_write("deleteItem", "DynamoDB table or key is invalid")
        assert input.key is not None
        return await _write_item(
            self.client,
            call,
            "deleteItem",
            "DeleteItem",
            "deleted",
            {"TableName": input.table_name, "Key": dict(sorted(input.key.items()))},
        )


class ScanItemsOperation:
    """Read one bounded page, including its continuation key."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated scan contract."""
        return SCAN_ITEMS_DEFINITION

    async def invoke(self, call: Call, input: ScanItemsInput) -> QueryAttempt[ItemPage]:
        """Scan one page with the supplied evaluation bound and cursor."""
        if (
            not _TABLE_NAME.fullmatch(input.table_name)
            or type(input.limit) is not int
            or not 0 <= input.limit <= 1000
            or (input.exclusive_start_key and not _valid_key(input.exclusive_start_key))
        ):
            return _scan_branch("defect", FailureKind.VALIDATION, "DynamoDB scan input is invalid")
        fields: dict[str, Any] = {"TableName": input.table_name}
        if input.limit:
            fields["Limit"] = input.limit
        if input.exclusive_start_key:
            fields["ExclusiveStartKey"] = dict(sorted(input.exclusive_start_key.items()))
        exchange = await self.client._send(call, "Scan", _json_body(fields))
        if exchange.error == "credential":
            return _scan_branch(
                "defect", FailureKind.AUTHENTICATION, "DynamoDB credentials are unavailable or invalid"
            )
        transient = _transient_failure(exchange, "scanItems", "scan")
        if transient is not None:
            failure, delay = transient
            return QueryAttempt.retry(failure, delay)
        if exchange.status != 200:
            return _scan_branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"DynamoDB rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _scan_branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "DynamoDB response exceeded the configured limit",
            )
        if exchange.error:
            return QueryAttempt.retry(
                _operation_failure("scanItems", FailureKind.TRANSPORT, "DynamoDB response was interrupted")
            )
        page = _decode_page(exchange.body)
        if page is None:
            return _scan_branch(
                "invalidResponse", FailureKind.PROTOCOL, "DynamoDB returned invalid scan JSON"
            )
        return QueryAttempt.branch_result("scanned", page, Receipt())


def _valid_item(item: object) -> TypeGuard[dict[str, Any]]:
    return (
        isinstance(item, dict)
        and 1 <= len(item) <= 400
        and all(
            isinstance(name, str)
            and 0 < len(name.encode()) <= 255
            and not any(character in name for character in "\x00\r\n")
            and isinstance(value, dict)
            and len(value) == 1
            for name, value in item.items()
        )
    )


def _json_body(fields: dict[str, Any]) -> bytes:
    return (
        json.dumps(fields, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        .translate({ord(ch): f"\\u{ord(ch):04x}" for ch in "<>&\u2028\u2029"})
        .encode()
    )


def _decode_page(body: bytes) -> ItemPage | None:
    document = _decode_object(body)
    if document is None:
        return None
    items = document.get("Items")
    count = document.get("Count")
    continuation = document.get("LastEvaluatedKey")
    if count is None:
        count = 0
    if (
        not isinstance(items, list)
        or type(count) is not int
        or count != len(items)
        or (continuation is not None and not _valid_key(continuation))
        or not all(_valid_item(item) for item in items)
    ):
        return None
    return ItemPage(tuple(items), count, continuation or {})


def _decode_object(body: bytes) -> dict[str, Any] | None:
    try:
        value = json.loads(body)
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


async def _write_item(
    client: Client, call: Call, operation: str, target: str, branch: str, fields: dict[str, Any]
) -> MutationAttempt[ItemWriteResult]:
    try:
        body = _json_body(fields)
    except (TypeError, ValueError):
        return _invalid_write(operation, "DynamoDB write input could not be encoded")
    exchange = await client._send(call, target, body)
    attempt = call.context.attempt if call.context is not None else 1
    if exchange.error == "credential":
        failure = _operation_failure(
            operation, FailureKind.AUTHENTICATION, "DynamoDB credentials are unavailable or invalid"
        )
        if attempt > 1:
            return MutationAttempt.retry(failure)
        return MutationAttempt.branch_result("defect", ItemWriteResult(), Receipt(), failure)
    transient = _transient_failure(exchange, operation, "write")
    if transient is not None:
        failure, delay = transient
        return MutationAttempt.retry(failure, delay)
    if exchange.status != 200:
        if attempt <= 1 and _is_definite_refusal(exchange):
            failure = _operation_failure(
                operation, FailureKind.PROVIDER_REJECTION, f"DynamoDB rejected HTTP {exchange.status}"
            )
            return MutationAttempt.branch_result("providerRejected", ItemWriteResult(), Receipt(), failure)
        return MutationAttempt.retry(
            _operation_failure(operation, FailureKind.TRANSPORT, "DynamoDB write outcome is unknown")
        )
    if exchange.error == "too_large":
        return MutationAttempt.retry(
            _operation_failure(
                operation, FailureKind.RESPONSE_TOO_LARGE, "DynamoDB response exceeded the configured limit"
            )
        )
    if exchange.error:
        return MutationAttempt.retry(
            _operation_failure(operation, FailureKind.TRANSPORT, "DynamoDB response was interrupted")
        )
    if _decode_object(exchange.body) is None:
        return MutationAttempt.retry(
            _operation_failure(operation, FailureKind.PROTOCOL, "DynamoDB returned invalid write JSON")
        )
    return MutationAttempt.branch_result(branch, ItemWriteResult(True), Receipt())


def _is_definite_refusal(exchange: _Exchange) -> bool:
    if exchange.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    document = _decode_object(exchange.body)
    if document is None or any(
        document.get(name) is not None and not isinstance(document[name], str) for name in ("__type", "code")
    ):
        return False
    return bool(document.get("__type") or document.get("code")) and "Attributes" not in document


def _transient_failure(exchange: _Exchange, operation: str, request: str) -> tuple[Failure, float] | None:
    if exchange.error == "request":
        return _operation_failure(operation, FailureKind.TRANSPORT, "DynamoDB request failed"), 0
    if exchange.status == 429 or (exchange.status != 200 and _is_throttled(exchange.body)):
        return _operation_failure(
            operation, FailureKind.RATE_LIMIT, f"DynamoDB rate limited the {request}"
        ), exchange.retry_after
    if exchange.status == 408 or exchange.status >= 500:
        return _operation_failure(
            operation, FailureKind.AVAILABILITY, "DynamoDB is temporarily unavailable"
        ), exchange.retry_after
    return None


def _operation_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amazon-dynamodb", operation, message)


def _invalid_write(operation: str, message: str) -> MutationAttempt[ItemWriteResult]:
    return MutationAttempt.branch_result(
        "defect", ItemWriteResult(), Receipt(), _operation_failure(operation, FailureKind.VALIDATION, message)
    )


def _scan_branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[ItemPage]:
    return QueryAttempt.branch_result(
        branch, ItemPage(last_evaluated_key={}), Receipt(), _operation_failure("scanItems", kind, message)
    )
