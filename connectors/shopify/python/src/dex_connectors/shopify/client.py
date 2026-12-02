# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Shopify provider reads and Go-compatible branch classification."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, TypeGuard, TypeVar
from urllib.parse import parse_qs, urlencode, urlsplit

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

from ._generated.config import Config as _GeneratedConfig
from ._generated.config import Credentials as _GeneratedCredentials
from ._generated.definitions import CONNECTOR_ID as CONNECTOR_ID
from ._generated.definitions import COUNT_ORDERS_DEFINITION, GET_PRODUCT_DEFINITION, LIST_PRODUCTS_DEFINITION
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
from .models import (
    CountOrdersInput,
    GetOrderInput,
    GetProductInput,
    ListOrdersInput,
    ListProductsInput,
    Order,
    OrderCount,
    OrderPage,
    Product,
    ProductPage,
)
from .writes import (
    CreateOrderOperation,
    CreateProductOperation,
    DeleteOrderOperation,
    DeleteProductOperation,
    UpdateOrderOperation,
    UpdateProductOperation,
)

API_VERSION = "2026-10"
_SHOP_SUBDOMAIN = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class Config(_GeneratedConfig):
    """Shopify settings; shop_subdomain is the <name> in <name>.myshopify.com; zero values use defaults."""

    shop_subdomain: str = ""


class Credentials(_GeneratedCredentials):
    """Shopify Admin API access token, resolved anew for every provider attempt."""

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
            raise ValueError("Shopify configuration is required")
        if credentials is None:
            raise ValueError("Shopify credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("timeout and maxResponseBytes must be positive")
        if not config.shop_subdomain:
            raise ValueError("configuration shopSubdomain is required")
        if _SHOP_SUBDOMAIN.fullmatch(config.shop_subdomain) is None:
            raise ValueError("shopSubdomain must contain lowercase letters, digits, or internal hyphens")
        self.base_url = validate_base_url(
            f"https://{config.shop_subdomain}.myshopify.com/admin/api/{API_VERSION}"
        )
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_orders(self) -> "ListOrdersOperation":
        """Bind the order page Query to this client."""
        return ListOrdersOperation(self)

    def get_order(self) -> "GetOrderOperation":
        """Bind the order lookup Query to this client."""
        return GetOrderOperation(self)

    def count_orders(self) -> "CountOrdersOperation":
        """Bind the count orders operation to this client."""
        return CountOrdersOperation(self)

    def create_order(self) -> "CreateOrderOperation":
        """Bind the create order operation to this client."""
        return CreateOrderOperation(self)

    def update_order(self) -> "UpdateOrderOperation":
        """Bind the update order operation to this client."""
        return UpdateOrderOperation(self)

    def delete_order(self) -> "DeleteOrderOperation":
        """Bind the delete order operation to this client."""
        return DeleteOrderOperation(self)

    def get_product(self) -> "GetProductOperation":
        """Bind the get product operation to this client."""
        return GetProductOperation(self)

    def list_products(self) -> "ListProductsOperation":
        """Bind the list products operation to this client."""
        return ListProductsOperation(self)

    def create_product(self) -> "CreateProductOperation":
        """Bind the create product operation to this client."""
        return CreateProductOperation(self)

    def update_product(self) -> "UpdateProductOperation":
        """Bind the update product operation to this client."""
        return UpdateProductOperation(self)

    def delete_product(self) -> "DeleteProductOperation":
        """Bind the delete product operation to this client."""
        return DeleteProductOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def authorize(self, call: Call) -> dict[str, str] | None:
        """Return the authentication headers, or None when credentials are unusable."""
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return None
        token = credentials.access_token.reveal()
        if not token or not is_header_safe_credential(token):
            return None
        return {"X-Shopify-Access-Token": token}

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
        """Send one GET and decode its provider JSON."""
        return await self._read_with_headers(
            call, operation, path, query, empty, success, lambda document, _: decode(document)
        )

    async def _read_with_headers(
        self,
        call: Call,
        operation: str,
        path: str,
        query: dict[str, str],
        empty: Output,
        success: str,
        decode: Callable[[Any, httpx.Headers], Output],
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
                "Shopify credentials are unavailable",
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
                value = decode(json.loads(body), response.headers)
            except (ValueError, TypeError, UnicodeDecodeError):
                return _failed(
                    operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "provider returned invalid JSON"
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


class GetOrderOperation:
    """Read one Shopify order by ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Shopify client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_ORDER_DEFINITION

    async def invoke(self, call: Call, input: GetOrderInput) -> QueryAttempt[Order]:
        """Validate the order ID, read once, then select a branch or safe retry."""
        operation = GET_ORDER_OPERATION_ID
        if not isinstance(input, GetOrderInput) or not _positive_id(input.order_id):
            return _failed(operation, DEFECT, Order(), FailureKind.VALIDATION, "orderId must be positive")
        return await self.client._read_with_headers(
            call, operation, f"/orders/{input.order_id}.json", {}, Order(), FOUND, _decode_order_envelope
        )


class ListOrdersOperation:
    """Read one page of Shopify orders in any status."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Shopify client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_ORDERS_DEFINITION

    async def invoke(self, call: Call, input: ListOrdersInput) -> QueryAttempt[OrderPage]:
        """Validate the limit, read once, then select a branch or safe retry."""
        operation = LIST_ORDERS_OPERATION_ID
        if (
            not isinstance(input, ListOrdersInput)
            or type(input.limit) is not int
            or not 0 <= input.limit <= 250
        ):
            return _failed(
                operation,
                DEFECT,
                OrderPage(),
                FailureKind.VALIDATION,
                "limit must be 1 through 250, or zero for provider default",
            )
        filters = {
            "status": input.status,
            "financial_status": input.financial_status,
            "fulfillment_status": input.fulfillment_status,
            "created_at_min": input.created_at_min,
            "created_at_max": input.created_at_max,
            "updated_at_min": input.updated_at_min,
            "updated_at_max": input.updated_at_max,
            "processed_at_min": input.processed_at_min,
            "processed_at_max": input.processed_at_max,
            "ids": input.ids,
            "attribution_app_id": input.attribution_app_id,
            "since_id": str(input.since_id) if input.since_id else "",
        }
        if input.page_info:
            if not _valid_cursor(input.page_info, filters):
                return _failed(
                    operation,
                    DEFECT,
                    OrderPage(),
                    FailureKind.VALIDATION,
                    "pageInfo cannot be combined with filters and must be a bounded opaque cursor",
                )
            query = {"page_info": input.page_info}
        else:
            if (
                input.status not in _ORDER_STATUSES
                or input.financial_status not in _FINANCIAL_STATUSES
                or input.fulfillment_status not in _FULFILLMENT_STATUSES
                or any(
                    value and not _valid_timestamp(value) for key, value in filters.items() if "_at_" in key
                )
                or not _valid_id_list(input.ids)
                or not _is_int64(input.since_id)
                or input.since_id < 0
                or input.attribution_app_id not in ("", "current")
                and not _numeric_id(input.attribution_app_id)
            ):
                return _failed(
                    operation, DEFECT, OrderPage(), FailureKind.VALIDATION, "order filters are invalid"
                )
            filters["status"] = input.status or "any"
            query = {key: value for key, value in filters.items() if value}
        if input.limit:
            query["limit"] = str(input.limit)
        return await self.client._read_with_headers(
            call, operation, "/orders.json", query, OrderPage(), LISTED, _decode_order_page
        )


class CountOrdersOperation:
    """Count Shopify orders with an optional status filter."""

    def __init__(self, client: Client) -> None:
        """Bind the Shopify client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract."""
        return COUNT_ORDERS_DEFINITION

    async def invoke(self, call: Call, input: CountOrdersInput) -> QueryAttempt[OrderCount]:
        """Count matching orders or classify the failure."""
        if input.status not in _ORDER_STATUSES:
            return _failed(
                "countOrders",
                DEFECT,
                OrderCount(),
                FailureKind.VALIDATION,
                "status must be open, closed, cancelled, or any",
            )
        return await self.client._read_with_headers(
            call,
            "countOrders",
            "/orders/count.json",
            {"status": input.status or "any"},
            OrderCount(),
            "counted",
            _decode_count,
        )


class GetProductOperation:
    """Read one Shopify product."""

    def __init__(self, client: Client) -> None:
        """Bind the Shopify client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract."""
        return GET_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: GetProductInput) -> QueryAttempt[Product]:
        """Read the product by ID or classify the failure."""
        if not _positive_id(input.product_id):
            return _failed(
                "getProduct", DEFECT, Product(), FailureKind.VALIDATION, "product ID must be positive"
            )
        return await self.client._read_with_headers(
            call,
            "getProduct",
            f"/products/{input.product_id}.json",
            {},
            Product(),
            FOUND,
            _decode_product_envelope,
        )


class ListProductsOperation:
    """Read one Shopify product page."""

    def __init__(self, client: Client) -> None:
        """Bind the Shopify client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest contract."""
        return LIST_PRODUCTS_DEFINITION

    async def invoke(self, call: Call, input: ListProductsInput) -> QueryAttempt[ProductPage]:
        """Read the selected product page and its cursor."""
        operation = "listProducts"
        if type(input.limit) is not int or not 0 <= input.limit <= 250:
            return _failed(
                operation,
                DEFECT,
                ProductPage(),
                FailureKind.VALIDATION,
                "limit must be 1 through 250 or zero",
            )
        filters = {
            "ids": input.ids,
            "status": input.status,
            "vendor": input.vendor,
            "product_type": input.product_type,
            "title": input.title,
        }
        if input.page_info:
            if not _valid_cursor(input.page_info, filters):
                return _failed(
                    operation,
                    DEFECT,
                    ProductPage(),
                    FailureKind.VALIDATION,
                    "pageInfo cannot be combined with filters",
                )
            query = {"page_info": input.page_info}
        else:
            if (
                not _valid_id_list(input.ids)
                or input.status not in _PRODUCT_STATUSES
                or any(len(value.encode()) > 255 for value in (input.vendor, input.product_type, input.title))
            ):
                return _failed(
                    operation, DEFECT, ProductPage(), FailureKind.VALIDATION, "product filters are invalid"
                )
            query = {key: value for key, value in filters.items() if value}
        if input.limit:
            query["limit"] = str(input.limit)
        return await self.client._read_with_headers(
            call, operation, "/products.json", query, ProductPage(), LISTED, _decode_product_page
        )


_ORDER_STATUSES = ("", "any", "open", "closed", "cancelled")
_FINANCIAL_STATUSES = (
    "",
    "any",
    "authorized",
    "pending",
    "paid",
    "partially_paid",
    "refunded",
    "voided",
    "partially_refunded",
    "unpaid",
)
_FULFILLMENT_STATUSES = ("", "any", "shipped", "partial", "unshipped", "unfulfilled")
_PRODUCT_STATUSES = ("", "active", "draft", "archived")


def _next_page_info(headers: httpx.Headers) -> str:
    for link in headers.get("link", "").split(","):
        target = re.search(r"<([^>]+)>", link)
        if target and 'rel="next"' in link:
            try:
                return parse_qs(urlsplit(target[1]).query).get("page_info", [""])[0]
            except ValueError:
                continue
    return ""


def _valid_cursor(cursor: str, filters: dict[str, str]) -> bool:
    return (
        len(cursor.encode()) <= 2048 and not any(c in cursor for c in " \r\n") and not any(filters.values())
    )


def _valid_timestamp(value: str) -> bool:
    if not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{1,2}:[0-9]{2}:[0-9]{2}(?:[.,][0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})",
        value,
    ):
        return False
    try:
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return True


def _valid_id_list(value: str) -> bool:
    if not value:
        return True
    ids = value.split(",")
    return len(ids) <= 250 and all(_numeric_id(identifier) for identifier in ids)


def _numeric_id(value: str) -> bool:
    return re.fullmatch(r"\+?0*[0-9]{1,19}", value) is not None and _positive_id(
        int(value.lstrip("+0") or "0")
    )


def _positive_id(value: Any) -> bool:
    return _is_int64(value) and value > 0


def _is_int64(value: Any) -> TypeGuard[int]:
    return type(value) is int and -(2**63) <= value < 2**63


def _decode_count(document: Any, headers: httpx.Headers) -> OrderCount:
    count = _object(document).get("count")
    if not _is_int64(count) or count < 0:
        raise ValueError("invalid count")
    return OrderCount(count)


def _decode_product_page(document: Any, headers: httpx.Headers) -> ProductPage:
    products = _object(document).get("products")
    if not isinstance(products, list):
        raise ValueError("missing products")
    summaries = tuple(_decode_product(value) for value in products)
    if any(product.id <= 0 or not product.title for product in summaries):
        raise ValueError("invalid product")
    return ProductPage(summaries, _next_page_info(headers))


def _decode_product_envelope(document: Any, headers: httpx.Headers) -> Product:
    product = _decode_product(_object(document).get("product"))
    if product.id <= 0 or not product.title:
        raise ValueError("missing product")
    return product


def _decode_product(value: Any) -> Product:
    product = _object(value) if value is not None else {}
    identifier = product.get("id")
    if identifier is None:
        identifier = 0
    if not _is_int64(identifier):
        raise ValueError("invalid product ID")
    return Product(
        identifier,
        *(
            _string(product, field)
            for field in ("title", "body_html", "vendor", "product_type", "handle", "tags", "status")
        ),
    )


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _decode_order_page(document: Any, headers: httpx.Headers) -> OrderPage:
    orders = _object(document).get("orders")
    if not isinstance(orders, list):
        raise ValueError
    return OrderPage(tuple(_decode_order(order) for order in orders), _next_page_info(headers))


def _decode_order_envelope(document: Any, headers: httpx.Headers) -> Order:
    order = _decode_order(_object(document).get("order") or {})
    if order.id <= 0:
        raise ValueError
    return order


def _decode_order(document: Any) -> Order:
    document = _object(document) if document is not None else {}
    order_id = document.get("id")
    if order_id is None:
        order_id = 0
    if not _is_int64(order_id):
        raise ValueError
    return Order(
        order_id,
        _string(document, "name"),
        _string(document, "financial_status"),
        _string(document, "total_price"),
        _string(document, "currency"),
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
