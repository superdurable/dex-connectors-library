# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Iterable operations with Go-compatible outcomes."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Never, TypeGuard, cast
from urllib.parse import quote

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

from ._generated import definitions
from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from .models import (
    DeleteUserInput,
    GetUserByIDInput,
    GetUserInput,
    SubscribeUserToListInput,
    TrackEventInput,
    UnsubscribeUserFromListInput,
    UpsertUserInput,
    UserIdentity,
    UserWriteResult,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str, operation: str = "getUser") -> Failure:
    return Failure(kind, "iterable", operation, message)


def _branch(
    branch: str, kind: FailureKind, message: str, operation: str = "getUser"
) -> QueryAttempt[UserIdentity]:
    return QueryAttempt.branch_result(branch, UserIdentity(), Receipt(), _failure(kind, message, operation))


def _retry(
    kind: FailureKind, message: str, delay: float = 0, operation: str = "getUser"
) -> QueryAttempt[UserIdentity]:
    return QueryAttempt.retry(_failure(kind, message, operation), delay)


def _valid_email(email: object) -> TypeGuard[str]:
    return (
        isinstance(email, str)
        and bool(email)
        and "@" in email
        and _bounded_text(email)
        and not any(
            ord(char) < 32 or 127 <= ord(char) <= 159 or char.isspace() or char in "/?#" for char in email
        )
    )


def _decode_user(body: bytes, requested_email: str) -> UserIdentity | None:
    """Treat an absent, null, or empty user as not found; Iterable may answer unknown emails with 200 {}."""
    raw: Any = json.loads(body, parse_constant=_reject_json_constant)
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError("user response is not an object")
    user: Any = raw.get("user")
    if user is None or user == {}:
        return None
    if not isinstance(user, dict):
        raise ValueError("user object invalid")
    email = user.get("email")
    user_id = user.get("userId", "")
    if (
        not isinstance(email, str)
        or not _valid_email(email)
        or email.lower() != requested_email.lower()
        or not isinstance(user_id, str)
    ):
        raise ValueError("user identity invalid")
    return UserIdentity(email, user_id)


class Client:
    """Resolve an API key per call and send bounded provider requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Iterable configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Iterable request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_user(self) -> GetUserOperation:
        """Bind the getUser Query to this client."""
        return GetUserOperation(self)

    def get_user_by_id(self) -> GetUserByIDOperation:
        """Bind the get user by id operation."""
        return GetUserByIDOperation(self)

    def track_event(self) -> TrackEventOperation:
        """Bind the track event operation."""
        return TrackEventOperation(self)

    def subscribe_user_to_list(self) -> SubscribeUserToListOperation:
        """Bind the subscribe user to list operation."""
        return SubscribeUserToListOperation(self)

    def unsubscribe_user_from_list(self) -> UnsubscribeUserFromListOperation:
        """Bind the unsubscribe user from list operation."""
        return UnsubscribeUserFromListOperation(self)

    def upsert_user(self) -> UpsertUserOperation:
        """Bind the upsert user operation."""
        return UpsertUserOperation(self)

    def delete_user(self) -> DeleteUserOperation:
        """Bind the delete user operation."""
        return DeleteUserOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _request(self, call: Call, method: str, path: str, body: bytes | None = None) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(api_key):
            return _Exchange(error="credential")
        headers = {"Accept": "application/json", "Api-Key": api_key}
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
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetUserOperation:
    """Read one user's ID, name, and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return definitions.GET_USER_DEFINITION

    async def invoke(self, call: Call, input: GetUserInput) -> QueryAttempt[UserIdentity]:
        """Classify user lookup outcomes consistently with Go."""
        if not isinstance(input, GetUserInput) or not _valid_email(input.email):
            return _branch(
                "defect", FailureKind.VALIDATION, "email must be 1–256 printable characters with @"
            )
        exchange = await self.client._request(call, "GET", "/users/" + quote(input.email, safe=""))
        failed = _classify_read(exchange, "getUser")
        if failed is not None:
            return failed
        try:
            user_identity = _decode_user(exchange.body, input.email)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Iterable returned invalid user JSON")
        if user_identity is None:
            return _branch("notFound", FailureKind.NOT_FOUND, "Iterable did not expose the user")
        return QueryAttempt.branch_result("found", user_identity, Receipt())


class GetUserByIDOperation:
    """Read a user by their stable Iterable ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return definitions.GET_USER_BY_ID_DEFINITION

    async def invoke(self, call: Call, input: GetUserByIDInput) -> QueryAttempt[UserIdentity]:
        """Validate the input and classify Iterable's response."""
        operation = "getUserByID"
        if not _valid_user_id(input.user_id):
            return _branch("defect", FailureKind.VALIDATION, "user ID must be path-safe", operation)
        response = await self.client._request(call, "GET", _user_path("", input.user_id))
        if response.error == "interrupted":
            return _retry(FailureKind.TRANSPORT, "Iterable response was interrupted", operation=operation)
        failed = _classify_read(response, operation)
        if failed is not None:
            return failed
        raw = _document(response.body)
        user = raw.get("user")
        if (
            not isinstance(user, dict)
            or user.get("userId") != input.user_id
            or not _valid_email(user.get("email"))
        ):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Iterable returned invalid user JSON", operation
            )
        return QueryAttempt.branch_result("found", UserIdentity(user["email"], input.user_id), Receipt())


class TrackEventOperation:
    """Track a custom event for one user."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.TRACK_EVENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: TrackEventInput) -> IdempotencyKey:
        """Keep the stable Dex identity across retries."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: TrackEventInput) -> MutationAttempt[UserWriteResult]:
        """Validate the input and classify Iterable's response."""
        operation = "trackEvent"
        if (
            not _valid_selection(input.email, input.user_id)
            or not input.event_name.strip()
            or not _bounded_text(input.event_name)
            or not _nonnegative(input.created_at)
            or not _nonnegative(input.campaign_id)
        ):
            return _invalid_write(operation)
        body = {
            **_identity(input.email, input.user_id),
            "id": str(call.idempotency_key),
            "eventName": input.event_name,
        }
        if input.data_fields:
            body["dataFields"] = input.data_fields
        if input.created_at:
            body["createdAt"] = input.created_at
        if input.campaign_id:
            body["campaignId"] = input.campaign_id
        return await _submit(self.client, call, operation, "/events/track", body, "tracked")


class SubscribeUserToListOperation:
    """Subscribe one user to a static list."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.SUBSCRIBE_USER_TO_LIST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SubscribeUserToListInput) -> IdempotencyKey:
        """Keep the stable Dex identity across retries."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: SubscribeUserToListInput) -> MutationAttempt[UserWriteResult]:
        """Validate the input and classify Iterable's response."""
        operation = "subscribeUserToList"
        if not _positive(input.list_id) or not _valid_selection(input.email, input.user_id):
            return _invalid_write(operation)
        body = {"listId": input.list_id, "subscribers": [_identity(input.email, input.user_id)]}
        return await _submit(
            self.client, call, operation, "/lists/subscribe", body, "subscribed", membership=True
        )


class UnsubscribeUserFromListOperation:
    """Remove one user from a static list."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.UNSUBSCRIBE_USER_FROM_LIST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UnsubscribeUserFromListInput) -> IdempotencyKey:
        """Keep the stable Dex identity across retries."""
        return IdempotencyKey(call_id)

    async def invoke(
        self, call: Call, input: UnsubscribeUserFromListInput
    ) -> MutationAttempt[UserWriteResult]:
        """Validate the input and classify Iterable's response."""
        operation = "unsubscribeUserFromList"
        if (
            not _positive(input.list_id)
            or not _valid_selection(input.email, input.user_id)
            or not _nonnegative(input.campaign_id)
        ):
            return _invalid_write(operation)
        body: dict[str, Any] = {
            "listId": input.list_id,
            "subscribers": [_identity(input.email, input.user_id)],
        }
        if input.campaign_id:
            body["campaignId"] = input.campaign_id
        if input.channel_unsubscribe:
            body["channelUnsubscribe"] = True
        return await _submit(
            self.client, call, operation, "/lists/unsubscribe", body, "unsubscribed", membership=True
        )


class UpsertUserOperation:
    """Create or update a profile by one identity."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.UPSERT_USER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpsertUserInput) -> IdempotencyKey:
        """Keep the stable Dex identity across retries."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpsertUserInput) -> MutationAttempt[UserWriteResult]:
        """Validate the input and classify Iterable's response."""
        operation = "upsertUser"
        if not _valid_selection(input.email, input.user_id):
            return _invalid_write(operation)
        body = _identity(input.email, input.user_id)
        if input.data_fields:
            body["dataFields"] = input.data_fields
        return await _submit(self.client, call, operation, "/users/update", body, "updated")


class DeleteUserOperation:
    """Delete a user by one identity."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.DELETE_USER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteUserInput) -> IdempotencyKey:
        """Keep the stable Dex identity across retries."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteUserInput) -> MutationAttempt[UserWriteResult]:
        """Validate the input and classify Iterable's response."""
        operation = "deleteUser"
        if not _valid_selection(input.email, input.user_id):
            return _invalid_write(operation)
        response = await self.client._request(call, "DELETE", _user_path(input.email, input.user_id))
        return _classify_write(response, operation, "deleted", has_not_found=True)


def _classify_read(exchange: _Exchange, operation: str) -> QueryAttempt[UserIdentity] | None:
    if exchange.error == "credential":
        return _branch(
            "defect", FailureKind.AUTHENTICATION, "Iterable credentials are unavailable or invalid", operation
        )
    if exchange.error == "request":
        return _retry(FailureKind.TRANSPORT, "Iterable request failed", operation=operation)
    if exchange.status == 429:
        return _retry(
            FailureKind.RATE_LIMIT, "Iterable rate limited the request", exchange.retry_after, operation
        )
    if exchange.status == 408 or exchange.status >= 500:
        return _retry(
            FailureKind.AVAILABILITY, "Iterable is temporarily unavailable", exchange.retry_after, operation
        )
    if exchange.status == 404:
        return _branch("notFound", FailureKind.NOT_FOUND, "Iterable did not expose the user", operation)
    if exchange.status != 200:
        return _branch(
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Iterable rejected HTTP {exchange.status}",
            operation,
        )
    if exchange.error == "too_large":
        return _branch(
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Iterable response exceeded the configured limit",
            operation,
        )
    if exchange.error:
        return _retry(FailureKind.TRANSPORT, "Iterable response was interrupted", operation=operation)
    return None


async def _submit(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    data: dict[str, Any],
    branch: str,
    *,
    membership: bool = False,
) -> MutationAttempt[UserWriteResult]:
    try:
        serialized = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        body = serialized.translate(_GO_JSON_ESCAPES).encode()
    except (ValueError, TypeError, RecursionError):
        return _invalid_write(operation)
    if len(body) > 65_536:
        return _invalid_write(operation)
    response = await client._request(call, "POST", path, body)
    return _classify_write(response, operation, branch, membership=membership)


_GO_JSON_ESCAPES = str.maketrans({character: f"\\u{ord(character):04x}" for character in "<>&\u2028\u2029"})
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


def _classify_write(
    response: _Exchange,
    operation: str,
    branch: str,
    *,
    membership: bool = False,
    has_not_found: bool = False,
) -> MutationAttempt[UserWriteResult]:
    if response.error == "credential":
        return _write_branch(
            operation, "defect", FailureKind.AUTHENTICATION, "Iterable credentials are unavailable"
        )
    if response.error and response.error != "too_large":
        return _write_retry(operation, FailureKind.TRANSPORT, "Iterable request or response was interrupted")
    if response.status == 429:
        return _write_retry(
            operation, FailureKind.RATE_LIMIT, "Iterable rate limited the request", response.retry_after
        )
    if response.status == 408 or response.status >= 500:
        return _write_retry(
            operation, FailureKind.AVAILABILITY, "Iterable is temporarily unavailable", response.retry_after
        )
    if response.status != 200:
        if not _definite_refusal(response.status, response.body):
            return _write_retry(
                operation, FailureKind.TRANSPORT, "Iterable write outcome is unknown", response.retry_after
            )
        if has_not_found and response.status == 404:
            return _write_branch(
                operation, "notFound", FailureKind.NOT_FOUND, "Iterable did not find the user"
            )
        return _write_branch(
            operation,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Iterable rejected HTTP {response.status}",
        )
    if response.error == "too_large":
        return _write_retry(
            operation, FailureKind.RESPONSE_TOO_LARGE, "Iterable write response exceeded the configured limit"
        )
    if not _confirmed(_document(response.body), membership):
        return _write_retry(
            operation, FailureKind.PROTOCOL, "Iterable write response did not confirm the result"
        )
    return MutationAttempt.branch_result(branch, UserWriteResult(accepted=True), Receipt())


def _confirmed(document: dict[str, Any], membership: bool) -> bool:
    if not membership:
        return _provider_field(document, "code") == "Success"
    succeeded = _provider_field(document, "successCount")
    failed = _provider_field(document, "failCount")
    return type(succeeded) is int and succeeded == 1 and type(failed) is int and failed == 0


def _provider_field(document: dict[str, Any], key: str) -> object:
    result: object = None
    for field, value in document.items():
        if field.lower() == key.lower():
            result = value
    return result


def _definite_refusal(status: int, body: bytes) -> bool:
    if status not in _REFUSAL_STATUSES:
        return False
    try:
        fields = _raw_fields(body)
    except (ValueError, RecursionError):
        return False
    return (
        not any(fields.get(key) == "true" for key in ("success", "accepted"))
        and all(fields.get(key) in (None, "null", "{}") for key in ("id", "data"))
        and any(
            fields.get(key) not in (None, "null", '""', "[]", "{}") for key in ("error", "errors", "message")
        )
    )


_JSON_WHITESPACE = re.compile(r"[ \t\r\n]*")


def _skip_whitespace(text: str, offset: int) -> int:
    return cast(re.Match[str], _JSON_WHITESPACE.match(text, offset)).end()


def _raw_fields(body: bytes) -> dict[str, str]:
    # Go's refusal contract evaluates each field's original JSON spelling.
    text = body.decode("utf-8").strip(" \t\r\n")
    decoder = json.JSONDecoder(parse_constant=_reject_json_constant)
    document = decoder.decode(text)
    if not isinstance(document, dict):
        return {}
    fields = {}
    offset = _skip_whitespace(text, 1)
    while text[offset] != "}":
        key, key_end = decoder.raw_decode(text, offset)
        colon = _skip_whitespace(text, key_end)
        start = _skip_whitespace(text, colon + 1)
        _, end = decoder.raw_decode(text, start)
        fields[key] = text[start:end]
        offset = _skip_whitespace(text, end)
        if text[offset] == ",":
            offset = _skip_whitespace(text, offset + 1)
    return fields


def _reject_json_constant(value: str) -> Never:
    raise ValueError("Iterable returned a non-JSON number")


def _document(body: bytes) -> dict[str, Any]:
    try:
        value = json.loads(body, parse_constant=_reject_json_constant)
    except (ValueError, RecursionError):
        return {}
    return value if isinstance(value, dict) else {}


def _invalid_write(operation: str) -> MutationAttempt[UserWriteResult]:
    return _write_branch(operation, "defect", FailureKind.VALIDATION, "Iterable write input is invalid")


def _write_branch(
    operation: str, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[UserWriteResult]:
    return MutationAttempt.branch_result(
        branch, UserWriteResult(), Receipt(), _failure(kind, message, operation)
    )


def _write_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[UserWriteResult]:
    return MutationAttempt.retry(_failure(kind, message, operation), delay)


def _identity(email: str, user_id: str) -> dict[str, Any]:
    return {"email": email} if email else {"userId": user_id}


def _user_path(email: str, user_id: str) -> str:
    prefix = "/users/byUserId/" if user_id else "/users/"
    return prefix + quote(user_id or email, safe=":@&=+$")


def _valid_selection(email: str, user_id: str) -> bool:
    return (not user_id and _valid_email(email)) or (not email and _valid_user_id(user_id))


def _valid_user_id(value: str) -> bool:
    return (
        bool(value)
        and _bounded_text(value)
        and value == value.strip()
        and not any(ord(char) < 32 or ord(char) == 127 or char in "/?#" for char in value)
    )


def _bounded_text(value: str) -> bool:
    try:
        return len(value.encode()) <= 256
    except UnicodeEncodeError:
        return False


def _nonnegative(value: int) -> bool:
    return type(value) is int and 0 <= value <= (1 << 63) - 1


def _positive(value: int) -> bool:
    return _nonnegative(value) and value > 0
