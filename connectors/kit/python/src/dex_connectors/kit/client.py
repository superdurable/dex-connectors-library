# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated Kit API requests with Go-compatible decisions."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, TypeGuard, TypeVar
from urllib.parse import urlencode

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
from ._generated.definitions import GET_SUBSCRIBER_DEFINITION, LIST_SUBSCRIBERS_DEFINITION
from .models import GetSubscriberInput, ListSubscribersInput, SubscriberMetadata, SubscribersPage

if TYPE_CHECKING:
    from . import management


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """One classified provider failure or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply the decision to an operation's empty output type."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


def _failure(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "kit", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _failure(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Kit returned invalid JSON"
    ).with_empty(empty)


def _is_positive_kit_id(value: object) -> bool:
    return type(value) is int and 0 < value <= (1 << 63) - 1


def _cursor_and_size(after: str, per_page: int) -> tuple[str, int] | None:
    if not isinstance(after, str) or type(per_page) is not int:
        return None
    try:
        cursor = after.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if len(cursor) > 2048 or per_page < 0 or per_page > 1000:
        return None
    return after, per_page or 20


class Client:
    """One redirect-safe provider transport with call-time credential resolution."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Kit configuration and credential source are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Kit response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Kit timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_subscribers(self) -> ListSubscribersOperation:
        """Bind the subscriber page Query."""
        return ListSubscribersOperation(self)

    def get_subscriber(self) -> GetSubscriberOperation:
        """Bind the subscriber metadata Query."""
        return GetSubscriberOperation(self)

    def upsert_subscriber(self) -> management.UpsertSubscriberOperation:
        """Create or update a subscriber by email address."""
        from .management import UpsertSubscriberOperation

        return UpsertSubscriberOperation(self)

    def list_tags(self) -> management.ListTagsOperation:
        """List one cursor page of tag IDs and names."""
        from .management import ListTagsOperation

        return ListTagsOperation(self)

    def create_tag(self) -> management.CreateTagOperation:
        """Create a tag, reusing a case-insensitive name match."""
        from .management import CreateTagOperation

        return CreateTagOperation(self)

    def tag_subscriber(self) -> management.TagSubscriberOperation:
        """Attach an existing tag to an existing subscriber."""
        from .management import TagSubscriberOperation

        return TagSubscriberOperation(self)

    def remove_tag_from_subscriber(self) -> management.RemoveTagFromSubscriberOperation:
        """Remove one tag from a subscriber."""
        from .management import RemoveTagFromSubscriberOperation

        return RemoveTagFromSubscriberOperation(self)

    def list_custom_fields(self) -> management.ListCustomFieldsOperation:
        """List one cursor page of subscriber custom fields."""
        from .management import ListCustomFieldsOperation

        return ListCustomFieldsOperation(self)

    def create_custom_field(self) -> management.CreateCustomFieldOperation:
        """Create or reuse a custom field by unique label."""
        from .management import CreateCustomFieldOperation

        return CreateCustomFieldOperation(self)

    def update_custom_field(self) -> management.UpdateCustomFieldOperation:
        """Replace a custom field's label."""
        from .management import UpdateCustomFieldOperation

        return UpdateCustomFieldOperation(self)

    def delete_custom_field(self) -> management.DeleteCustomFieldOperation:
        """Delete a custom field and its subscriber values."""
        from .management import DeleteCustomFieldOperation

        return DeleteCustomFieldOperation(self)

    def list_forms(self) -> management.ListFormsOperation:
        """List one cursor page of Kit forms and landing pages."""
        from .management import ListFormsOperation

        return ListFormsOperation(self)

    def list_form_subscribers(self) -> management.ListFormSubscribersOperation:
        """List one cursor page of a form's subscribers."""
        from .management import ListFormSubscribersOperation

        return ListFormSubscribersOperation(self)

    def add_subscriber_to_form(self) -> management.AddSubscriberToFormOperation:
        """Add an existing subscriber to a form with a referrer URL."""
        from .management import AddSubscriberToFormOperation

        return AddSubscriberToFormOperation(self)

    def list_sequences(self) -> management.ListSequencesOperation:
        """List one cursor page of Kit email sequences."""
        from .management import ListSequencesOperation

        return ListSequencesOperation(self)

    def list_sequence_subscribers(self) -> management.ListSequenceSubscribersOperation:
        """List one cursor page of a sequence's subscribers."""
        from .management import ListSequenceSubscribersOperation

        return ListSequenceSubscribersOperation(self)

    def add_subscriber_to_sequence(self) -> management.AddSubscriberToSequenceOperation:
        """Add an existing subscriber to a sequence with bounded sends."""
        from .management import AddSubscriberToSequenceOperation

        return AddSubscriberToSequenceOperation(self)

    def list_tag_subscribers(self) -> management.ListTagSubscribersOperation:
        """List one cursor page of subscribers who have a tag."""
        from .management import ListTagSubscribersOperation

        return ListTagSubscribersOperation(self)

    async def aclose(self) -> None:
        """Close the provider transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str, has_not_found: bool) -> Any:
        """Fetch JSON or return a classified failure without exposing provider data."""
        exchange = await self._request(call, "GET", path)
        if exchange.error == "credential":
            return _failure(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        if exchange.error == "request":
            return _Outcome("", Failure(FailureKind.TRANSPORT, "kit", operation, "Kit request failed"), True)
        status = exchange.status
        if status == 429:
            return _Outcome(
                "",
                Failure(FailureKind.RATE_LIMIT, "kit", operation, "Kit rate limited the request"),
                True,
                exchange.retry_after,
            )
        if status == 408 or status >= 500:
            return _Outcome(
                "",
                Failure(FailureKind.AVAILABILITY, "kit", operation, "Kit is temporarily unavailable"),
                True,
                exchange.retry_after,
            )
        if status == 404 and has_not_found:
            return _failure(operation, "notFound", FailureKind.NOT_FOUND, "Kit did not find the resource")
        if status != 200:
            return _failure(
                operation, "providerRejected", FailureKind.PROVIDER_REJECTION, f"Kit rejected HTTP {status}"
            )
        if exchange.error == "too_large":
            return _failure(
                operation,
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Kit response exceeded the configured limit",
            )
        if exchange.error == "echoed_credential":
            return _failure(operation, "invalidResponse", FailureKind.PROTOCOL, "Kit returned invalid JSON")
        if exchange.error:
            return _Outcome(
                "", Failure(FailureKind.TRANSPORT, "kit", operation, "Kit response was interrupted"), True
            )
        try:
            return json.loads(exchange.body)
        except ValueError:
            return _failure(operation, "invalidResponse", FailureKind.PROTOCOL, "Kit returned invalid JSON")

    async def _request(self, call: Call, method: str, path: str, body: bytes | None = None) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.api_key.reveal()
            if not is_header_safe_credential(token):
                return _Exchange(error="credential")
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        headers = {"Accept": "application/json", "X-Kit-Api-Key": token}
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
                response_body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(response.status_code, retry_after=retry_after, error="interrupted")
            if token.encode() in response_body:
                return _Exchange(response.status_code, retry_after=retry_after, error="echoed_credential")
            return _Exchange(response.status_code, response_body, retry_after)
        finally:
            await response.aclose()


class ListSubscribersOperation:
    """List one cursor page of Kit subscribers."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_SUBSCRIBERS_DEFINITION

    async def invoke(self, call: Call, input: ListSubscribersInput) -> QueryAttempt[SubscribersPage]:
        """Fetch one subscriber page or select a Go-compatible optional branch."""
        empty = SubscribersPage()
        pagination = (
            _cursor_and_size(input.after, input.per_page) if isinstance(input, ListSubscribersInput) else None
        )
        if pagination is None:
            return _failure(
                "listSubscribers", "defect", FailureKind.VALIDATION, "cursor or perPage is invalid"
            ).with_empty(empty)
        after, per_page = pagination
        query = {"per_page": str(per_page), "slim": "true"}
        if after:
            query["after"] = after
        response = await self.client.get(call, "listSubscribers", "/subscribers?" + urlencode(query), False)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        try:
            return QueryAttempt.branch_result("listed", _subscribers_page(response, per_page), Receipt())
        except ValueError:
            return _invalid("listSubscribers", empty)


class GetSubscriberOperation:
    """Read one subscriber without embedded custom fields."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_SUBSCRIBER_DEFINITION

    async def invoke(self, call: Call, input: GetSubscriberInput) -> QueryAttempt[SubscriberMetadata]:
        """Fetch subscriber metadata after validating its numeric ID."""
        empty = SubscriberMetadata()
        if not isinstance(input, GetSubscriberInput) or not _is_positive_kit_id(input.subscriber_id):
            return _failure(
                "getSubscriber", "defect", FailureKind.VALIDATION, "subscriber ID must be positive"
            ).with_empty(empty)
        response = await self.client.get(call, "getSubscriber", f"/subscribers/{input.subscriber_id}", True)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        subscriber = response.get("subscriber") if isinstance(response, dict) else None
        if not _valid_subscriber(subscriber):
            return _invalid("getSubscriber", empty)
        return QueryAttempt.branch_result("found", _subscriber_metadata(subscriber), Receipt())


def _valid_subscriber(value: object) -> TypeGuard[dict[str, Any]]:
    return (
        isinstance(value, dict)
        and _is_positive_kit_id(value.get("id"))
        and isinstance(value.get("email_address"), str)
        and bool(value["email_address"])
        and isinstance(value.get("state"), str)
        and bool(value["state"])
        and (value.get("first_name") is None or isinstance(value["first_name"], str))
    )


def _subscriber_metadata(value: dict[str, Any]) -> SubscriberMetadata:
    return SubscriberMetadata(
        value["id"], value["email_address"], value.get("first_name") or "", value["state"]
    )


def _subscribers_page(response: object, per_page: int) -> SubscribersPage:
    if not isinstance(response, dict):
        raise ValueError("Kit returned invalid subscriber page")
    subscribers = response.get("subscribers")
    page = response.get("pagination")
    if not isinstance(subscribers, list) or not isinstance(page, dict):
        raise ValueError("Kit returned invalid subscriber page")
    has_next = page.get("has_next_page", False)
    next_cursor = page.get("end_cursor", "")
    if type(has_next) is not bool or (has_next and (not isinstance(next_cursor, str) or not next_cursor)):
        raise ValueError("Kit returned invalid subscriber page")
    if any(not _valid_subscriber(item) for item in subscribers):
        raise ValueError("Kit returned invalid subscriber page")
    return SubscribersPage(
        tuple(_subscriber_metadata(item) for item in subscribers),
        has_next,
        next_cursor if has_next else "",
        per_page,
    )
