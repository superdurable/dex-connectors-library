# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Chargebee billing metadata reads with Go-compatible outcomes."""

from __future__ import annotations

import base64
import json
from collections.abc import Callable
from dataclasses import dataclass, field, fields, is_dataclass
from datetime import UTC, datetime
from typing import Any, Generic, TypeVar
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

from ._generated import definitions
from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_SUBSCRIPTION_DEFINITION as GET_SUBSCRIPTION_DEFINITION
from .models import (
    CustomerIdentity,
    CustomerPage,
    EventPage,
    EventSummary,
    GetCustomerInput,
    GetEventInput,
    GetInvoiceInput,
    GetSubscriptionInput,
    InvoicePage,
    InvoiceStatus,
    ListCustomersInput,
    ListEventsInput,
    ListInvoicesInput,
    ListSubscriptionsInput,
    SubscriptionPage,
    SubscriptionStatus,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""
    credential: Credentials | None = field(default=None, repr=False)


class Client:
    """Resolve an API key per call and read selected Chargebee metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Chargebee configuration and credential source are required")
        if (
            config.timeout_seconds < 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 0
        ):
            raise ValueError("Chargebee request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes or 1_048_576
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds or 15)
        self._owns_client = http_client is None

    def get_subscription(self) -> GetSubscriptionOperation:
        """Bind the getSubscription Query to this client."""
        return GetSubscriptionOperation(self)

    def list_subscriptions(self) -> ListSubscriptionsOperation:
        """Bind the listSubscriptions Query to this client."""
        return ListSubscriptionsOperation(self)

    def get_customer(self) -> GetCustomerOperation:
        """Bind the getCustomer Query to this client."""
        return GetCustomerOperation(self)

    def list_customers(self) -> ListCustomersOperation:
        """Bind the listCustomers Query to this client."""
        return ListCustomersOperation(self)

    def get_invoice(self) -> GetInvoiceOperation:
        """Bind the getInvoice Query to this client."""
        return GetInvoiceOperation(self)

    def list_invoices(self) -> ListInvoicesOperation:
        """Bind the listInvoices Query to this client."""
        return ListInvoicesOperation(self)

    def get_event(self) -> GetEventOperation:
        """Bind the getEvent Query to this client."""
        return GetEventOperation(self)

    def list_events(self) -> ListEventsOperation:
        """Bind the listEvents Query to this client."""
        return ListEventsOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, path: str) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(api_key) or ":" in api_key:
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Basic " + base64.b64encode((api_key + ":").encode()).decode("ascii"),
                },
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
                status=response.status_code, body=body, retry_after=retry_after, credential=credential
            )
        finally:
            await response.aclose()


_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Item = TypeVar("_Item")


def _read_object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected a Chargebee object")
    return value


def _text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected a string")
    return value


def _int64(data: dict[str, Any], key: str) -> int:
    value = data.get(key)
    if type(value) is not int or not -(1 << 63) <= value < (1 << 63):
        raise ValueError("expected a signed 64-bit integer")
    return value


def _identity(data: dict[str, Any], requested: str) -> str:
    value = _text(data, "id")
    if not value or (requested and value != requested):
        raise ValueError("resource identity differs")
    return value


def _subscription(data: dict[str, Any], requested: str) -> SubscriptionStatus:
    status, currency = _text(data, "status"), _text(data, "currency_code")
    # Go's TrimSpace excludes the four ASCII information separators.
    if (
        not status
        or all(c.isspace() and c not in "\x1c\x1d\x1e\x1f" for c in status)
        or len(currency.encode()) != 3
    ):
        raise ValueError("invalid subscription metadata")
    return SubscriptionStatus(_identity(data, requested), currency, status)


def _customer(data: dict[str, Any], requested: str) -> CustomerIdentity:
    return CustomerIdentity(_identity(data, requested), _text(data, "email"))


def _invoice(data: dict[str, Any], requested: str) -> InvoiceStatus:
    status, currency = _text(data, "status"), _text(data, "currency_code")
    if not status or len(currency.encode()) != 3:
        raise ValueError("invalid invoice metadata")
    return InvoiceStatus(_identity(data, requested), status, currency, _int64(data, "total"))


def _event(data: dict[str, Any], requested: str) -> EventSummary:
    event_type, occurred_at = _text(data, "event_type"), _int64(data, "occurred_at")
    if not event_type or occurred_at <= 0:
        raise ValueError("invalid event metadata")
    return EventSummary(_identity(data, requested), event_type, occurred_at)


def _page(
    wire: dict[str, Any], resource: str, decode: Callable[[dict[str, Any], str], _Item]
) -> tuple[tuple[_Item, ...], str]:
    items = wire.get("list")
    if not isinstance(items, list):
        raise ValueError("missing Chargebee list")
    return tuple(decode(_read_object(_read_object(row).get(resource)), "") for row in items), _text(
        wire, "next_offset"
    )


def _page_path(resource: str, limit: int, offset: str) -> str:
    if (
        type(limit) is not int
        or not 0 <= limit <= 100
        or not isinstance(offset, str)
        or len(offset.encode()) > 1000
        or "\r" in offset
        or "\n" in offset
    ):
        raise ValueError("invalid Chargebee pagination")
    query: dict[str, str] = {}
    if limit:
        query["limit"] = str(limit)
    if offset:
        query["offset"] = offset
    return "/" + resource + ("?" + urlencode(query) if query else "")


def _resource_path(resource: str, identifier: str) -> str:
    if (
        not isinstance(identifier, str)
        or not 1 <= len(identifier) <= 50
        or not identifier.isascii()
        or not all(c.isalnum() or c in "-_" for c in identifier)
    ):
        raise ValueError("invalid Chargebee resource ID")
    return "/" + resource + "/" + identifier


def _contains_credential(value: object, secrets: tuple[str, str]) -> bool:
    if isinstance(value, str):
        return any(secret in value for secret in secrets)
    if isinstance(value, tuple):
        return any(_contains_credential(item, secrets) for item in value)
    if is_dataclass(value) and not isinstance(value, type):
        return any(_contains_credential(getattr(value, f.name), secrets) for f in fields(value))
    return False


def _invalid_constant(value: str) -> Any:
    raise ValueError("non-JSON constant")


class _ChargebeeQuery(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        input_type: type[_Input],
        empty: type[_Output],
        branch: str,
        path: Callable[[_Input], str],
        decode: Callable[[dict[str, Any], _Input], _Output],
    ) -> None:
        self.client = client
        self._definition = definition
        self._input_type = input_type
        self._empty = empty
        self._branch = branch
        self._path = path
        self._decode = decode

    def definition(self) -> QueryDefinition:
        """Return the generated definition for this Query."""
        return self._definition

    def _failed(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(
            branch,
            self._empty(),
            Receipt(),
            Failure(kind, "chargebee", self._definition.operation.operation_id, message),
        )

    def _retry(self, kind: FailureKind, delay: float = 0) -> QueryAttempt[_Output]:
        return QueryAttempt.retry(
            Failure(kind, "chargebee", self._definition.operation.operation_id, "Chargebee request failed"),
            delay,
        )

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Read one bounded response and classify it by the operation's branch contract."""
        try:
            if not isinstance(input, self._input_type):
                raise ValueError("unexpected input")
            path = self._path(input)
        except (TypeError, ValueError):
            return self._failed("defect", FailureKind.VALIDATION, "Invalid resource ID or page selection")
        exchange = await self.client._get(call, path)
        if exchange.error == "credential":
            return self._failed("defect", FailureKind.AUTHENTICATION, "Chargebee credential unavailable")
        if exchange.error == "request":
            return self._retry(FailureKind.TRANSPORT)
        if exchange.status == 429:
            return self._retry(FailureKind.RATE_LIMIT, exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return self._retry(FailureKind.AVAILABILITY, exchange.retry_after)
        if exchange.status == 404 and self._branch == "found":
            return self._failed("notFound", FailureKind.NOT_FOUND, "Chargebee did not find the resource")
        if exchange.status != 200:
            return self._failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Chargebee rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return self._failed(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Chargebee response exceeded the limit"
            )
        if exchange.error:
            return self._retry(FailureKind.TRANSPORT)
        try:
            wire = json.loads(
                exchange.body.decode("utf-8", errors="replace"),
                object_pairs_hook=lambda pairs: {k.lower(): v for k, v in pairs},
                parse_constant=_invalid_constant,
            )
            output = self._decode(_read_object(wire), input)
        except (ValueError, TypeError, RecursionError):
            return self._failed(
                "invalidResponse", FailureKind.PROTOCOL, "Chargebee returned invalid metadata"
            )
        assert exchange.credential is not None
        key = exchange.credential.api_key.reveal()
        if _contains_credential(output, (key, base64.b64encode((key + ":").encode()).decode("ascii"))):
            return self._failed(
                "defect", FailureKind.AUTHENTICATION, "Chargebee returned the connection credential"
            )
        return QueryAttempt.branch_result(self._branch, output, Receipt())


class GetSubscriptionOperation(_ChargebeeQuery[GetSubscriptionInput, SubscriptionStatus]):
    """Read one subscription from Chargebee."""

    def __init__(self, client: Client) -> None:
        """Bind the operation to the configured provider client."""
        super().__init__(
            client,
            definitions.GET_SUBSCRIPTION_DEFINITION,
            GetSubscriptionInput,
            SubscriptionStatus,
            "found",
            lambda request: _resource_path("subscriptions", request.subscription_id),
            lambda wire, request: _subscription(
                _read_object(wire.get("subscription")), request.subscription_id
            ),
        )


class ListSubscriptionsOperation(_ChargebeeQuery[ListSubscriptionsInput, SubscriptionPage]):
    """Read one page of subscriptions from Chargebee."""

    def __init__(self, client: Client) -> None:
        """Bind the operation to the configured provider client."""
        super().__init__(
            client,
            definitions.LIST_SUBSCRIPTIONS_DEFINITION,
            ListSubscriptionsInput,
            SubscriptionPage,
            "listed",
            lambda request: _page_path("subscriptions", request.limit, request.offset),
            lambda wire, request: SubscriptionPage(*_page(wire, "subscription", _subscription)),
        )


class GetCustomerOperation(_ChargebeeQuery[GetCustomerInput, CustomerIdentity]):
    """Read one customer from Chargebee."""

    def __init__(self, client: Client) -> None:
        """Bind the operation to the configured provider client."""
        super().__init__(
            client,
            definitions.GET_CUSTOMER_DEFINITION,
            GetCustomerInput,
            CustomerIdentity,
            "found",
            lambda request: _resource_path("customers", request.customer_id),
            lambda wire, request: _customer(_read_object(wire.get("customer")), request.customer_id),
        )


class ListCustomersOperation(_ChargebeeQuery[ListCustomersInput, CustomerPage]):
    """Read one page of customers from Chargebee."""

    def __init__(self, client: Client) -> None:
        """Bind the operation to the configured provider client."""
        super().__init__(
            client,
            definitions.LIST_CUSTOMERS_DEFINITION,
            ListCustomersInput,
            CustomerPage,
            "listed",
            lambda request: _page_path("customers", request.limit, request.offset),
            lambda wire, request: CustomerPage(*_page(wire, "customer", _customer)),
        )


class GetInvoiceOperation(_ChargebeeQuery[GetInvoiceInput, InvoiceStatus]):
    """Read one invoice from Chargebee."""

    def __init__(self, client: Client) -> None:
        """Bind the operation to the configured provider client."""
        super().__init__(
            client,
            definitions.GET_INVOICE_DEFINITION,
            GetInvoiceInput,
            InvoiceStatus,
            "found",
            lambda request: _resource_path("invoices", request.invoice_id),
            lambda wire, request: _invoice(_read_object(wire.get("invoice")), request.invoice_id),
        )


class ListInvoicesOperation(_ChargebeeQuery[ListInvoicesInput, InvoicePage]):
    """Read one page of invoices from Chargebee."""

    def __init__(self, client: Client) -> None:
        """Bind the operation to the configured provider client."""
        super().__init__(
            client,
            definitions.LIST_INVOICES_DEFINITION,
            ListInvoicesInput,
            InvoicePage,
            "listed",
            lambda request: _page_path("invoices", request.limit, request.offset),
            lambda wire, request: InvoicePage(*_page(wire, "invoice", _invoice)),
        )


class GetEventOperation(_ChargebeeQuery[GetEventInput, EventSummary]):
    """Read one event from Chargebee."""

    def __init__(self, client: Client) -> None:
        """Bind the operation to the configured provider client."""
        super().__init__(
            client,
            definitions.GET_EVENT_DEFINITION,
            GetEventInput,
            EventSummary,
            "found",
            lambda request: _resource_path("events", request.event_id),
            lambda wire, request: _event(_read_object(wire.get("event")), request.event_id),
        )


class ListEventsOperation(_ChargebeeQuery[ListEventsInput, EventPage]):
    """Read one page of events from Chargebee."""

    def __init__(self, client: Client) -> None:
        """Bind the operation to the configured provider client."""
        super().__init__(
            client,
            definitions.LIST_EVENTS_DEFINITION,
            ListEventsInput,
            EventPage,
            "listed",
            lambda request: _page_path("events", request.limit, request.offset),
            lambda wire, request: EventPage(*_page(wire, "event", _event)),
        )
