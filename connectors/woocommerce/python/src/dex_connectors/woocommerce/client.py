# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""WooCommerce provider reads and Go-compatible branch classification."""

from __future__ import annotations

import base64
import json
from collections.abc import Callable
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

from . import operations
from ._generated.config import Config as _GeneratedConfig
from ._generated.config import Credentials as _GeneratedCredentials
from ._generated.definitions import CONNECTOR_ID as CONNECTOR_ID
from ._generated.definitions import DEFECT as DEFECT
from ._generated.definitions import FOUND as FOUND
from ._generated.definitions import GET_ORDER_DEFINITION as GET_ORDER_DEFINITION
from ._generated.definitions import GET_ORDER_OPERATION_ID as GET_ORDER_OPERATION_ID
from ._generated.definitions import INVALID_RESPONSE as INVALID_RESPONSE
from ._generated.definitions import LIST_ORDERS_DEFINITION as LIST_ORDERS_DEFINITION
from ._generated.definitions import LIST_ORDERS_OPERATION_ID as LIST_ORDERS_OPERATION_ID
from ._generated.definitions import LISTED as LISTED
from ._generated.definitions import NOT_FOUND as NOT_FOUND
from ._generated.definitions import PROVIDER_REJECTED as PROVIDER_REJECTED
from .models import GetOrderInput, ListOrdersInput, Order, OrderPage

_API_PATH = "/wp-json/wc/v3"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class Config(_GeneratedConfig):
    """WooCommerce settings; store_url is the WordPress Site Address, other zero values use defaults."""

    store_url: str = ""


class Credentials(_GeneratedCredentials):
    """WooCommerce REST API consumer key pair, resolved anew for every provider attempt."""

    __slots__ = ()


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("WooCommerce configuration is required")
        if credentials is None:
            raise ValueError("WooCommerce credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("timeout and maxResponseBytes must be positive")
        if not config.store_url:
            raise ValueError("configuration storeUrl is required")
        store_url = validate_base_url(config.store_url)
        if store_url.lower().endswith(_API_PATH):
            raise ValueError("storeUrl must be the WordPress Site Address without /wp-json/wc/v3")
        self.base_url = store_url + _API_PATH
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_orders(self) -> ListOrdersOperation:
        """Bind the order page Query to this client."""
        return ListOrdersOperation(self)

    def get_order(self) -> GetOrderOperation:
        """Bind the order lookup Query to this client."""
        return GetOrderOperation(self)

    def create_order(self) -> operations.CreateOrderOperation:
        """Bind the create order operation."""
        return operations.CreateOrderOperation(self)

    def update_order(self) -> operations.UpdateOrderOperation:
        """Bind the update order operation."""
        return operations.UpdateOrderOperation(self)

    def list_customers(self) -> operations.ListCustomersOperation:
        """Bind the list customers operation."""
        return operations.ListCustomersOperation(self)

    def get_customer(self) -> operations.GetCustomerOperation:
        """Bind the get customer operation."""
        return operations.GetCustomerOperation(self)

    def create_customer(self) -> operations.CreateCustomerOperation:
        """Bind the create customer operation."""
        return operations.CreateCustomerOperation(self)

    def update_customer(self) -> operations.UpdateCustomerOperation:
        """Bind the update customer operation."""
        return operations.UpdateCustomerOperation(self)

    def delete_customer(self) -> operations.DeleteCustomerOperation:
        """Bind the delete customer operation."""
        return operations.DeleteCustomerOperation(self)

    def list_products(self) -> operations.ListProductsOperation:
        """Bind the list products operation."""
        return operations.ListProductsOperation(self)

    def get_product(self) -> operations.GetProductOperation:
        """Bind the get product operation."""
        return operations.GetProductOperation(self)

    def create_product(self) -> operations.CreateProductOperation:
        """Bind the create product operation."""
        return operations.CreateProductOperation(self)

    def update_product(self) -> operations.UpdateProductOperation:
        """Bind the update product operation."""
        return operations.UpdateProductOperation(self)

    def delete_product(self) -> operations.DeleteProductOperation:
        """Bind the delete product operation."""
        return operations.DeleteProductOperation(self)

    def delete_order(self) -> operations.DeleteOrderOperation:
        """Bind the delete order operation."""
        return operations.DeleteOrderOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def authorize(self, call: Call) -> dict[str, str] | None:
        """Return the authentication headers, or None when credentials are unusable."""
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return None
        key = credentials.consumer_key.reveal()
        secret = credentials.consumer_secret.reveal()
        if (
            not key
            or not secret
            or not is_header_safe_credential(key)
            or not is_header_safe_credential(secret)
        ):
            return None
        return {"Authorization": "Basic " + base64.b64encode(f"{key}:{secret}".encode()).decode()}

    async def execute_read(
        self,
        call: Call,
        operation: str,
        path: str,
        query: dict[str, str],
        empty: Output,
        success: str,
        decode: Callable[[Any], Output],
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go executeRead helper."""
        endpoint = self.base_url + path
        if query:
            endpoint += "?" + urlencode(sorted(query.items()))
        headers = await self.authorize(call)
        if headers is None:
            return _failed(
                operation,
                DEFECT,
                empty,
                FailureKind.AUTHENTICATION,
                "WooCommerce credentials are unavailable",
            )
        try:
            request = self.http_client.build_request(
                "GET", endpoint, headers={"Accept": "application/json", **headers}
            )
        except (httpx.HTTPError, ValueError):
            return _failed(
                operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "provider request could not be built"
            )
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _retry(operation, FailureKind.AVAILABILITY, "provider read failed", 0)
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return _retry(
                    operation, FailureKind.RATE_LIMIT, "provider rate limited the read", retry_after
                )
            if status == 408 or status >= 500:
                return _retry(
                    operation,
                    FailureKind.AVAILABILITY,
                    "provider read is temporarily unavailable",
                    retry_after,
                )
            if status == 404:
                return _failed(
                    operation, NOT_FOUND, empty, FailureKind.PROVIDER_REJECTION, "resource was not found"
                )
            if status == 401:
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.AUTHENTICATION,
                    "provider rejected credentials",
                )
            if status == 403:
                return _failed(
                    operation, PROVIDER_REJECTED, empty, FailureKind.AUTHORIZATION, "provider denied access"
                )
            if status != 200:
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected read with HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted", 0)
            try:
                value = decode(json.loads(body))
            except (ValueError, TypeError, UnicodeDecodeError):
                return _failed(
                    operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "provider returned invalid JSON"
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


class ListOrdersOperation:
    """Read one page of WooCommerce orders."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("WooCommerce client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_ORDERS_DEFINITION

    async def invoke(self, call: Call, input: ListOrdersInput) -> QueryAttempt[OrderPage]:
        """Validate the page, read once, then select a branch or safe retry."""
        operation = LIST_ORDERS_OPERATION_ID
        query = (
            operations._page_query(input.page, input.per_page) if isinstance(input, ListOrdersInput) else None
        )
        if query is None:
            return _failed(
                operation,
                DEFECT,
                OrderPage(),
                FailureKind.VALIDATION,
                "page must be positive and perPage at most 100",
            )
        return await self.client.execute_read(
            call, operation, "/orders", query, OrderPage(), LISTED, _decode_order_page
        )


class GetOrderOperation:
    """Read one WooCommerce order by ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("WooCommerce client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_ORDER_DEFINITION

    async def invoke(self, call: Call, input: GetOrderInput) -> QueryAttempt[Order]:
        """Validate the order ID, read once, then select a branch or safe retry."""
        operation = GET_ORDER_OPERATION_ID
        if not isinstance(input, GetOrderInput) or not operations._positive(input.order_id):
            return _failed(operation, DEFECT, Order(), FailureKind.VALIDATION, "orderId must be positive")
        return await self.client.execute_read(
            call, operation, f"/orders/{input.order_id}", {}, Order(), FOUND, _decode_complete_order
        )


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _decode_order_page(document: Any) -> OrderPage:
    if not isinstance(document, list):
        raise ValueError
    return OrderPage(tuple(_decode_order(order) for order in document))


def _decode_complete_order(document: Any) -> Order:
    order = _decode_order(document)
    if order.id <= 0:
        raise ValueError
    return order


def _decode_order(document: Any) -> Order:
    document = _object(document) if document is not None else {}
    order_id = document.get("id")
    if order_id is None:
        order_id = 0
    if not operations._signed_int(order_id):
        raise ValueError
    return Order(
        order_id, _string(document, "status"), _string(document, "total"), _string(document, "currency")
    )


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError
    return value


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value
