# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""WooCommerce order, customer, and product operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeGuard, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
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
    parse_retry_after,
    read_bounded_body,
    send_traced,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import client as transport
from ._generated import definitions
from .models import (
    CreateCustomerInput,
    CreateOrderInput,
    CreateProductInput,
    Customer,
    CustomerPage,
    DeleteCustomerInput,
    DeleteOrderInput,
    DeleteProductInput,
    GetCustomerInput,
    GetProductInput,
    ListCustomersInput,
    ListProductsInput,
    Order,
    Product,
    ProductPage,
    UpdateCustomerInput,
    UpdateOrderInput,
    UpdateProductInput,
)

Resource = TypeVar("Resource", bound=Order | Customer | Product)


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: transport.Client) -> None:
        """Bind the authenticated WooCommerce client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: transport.Client) -> None:
        """Bind the authenticated WooCommerce client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation definition."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the same Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))


class CreateOrderOperation(_Mutation):
    """Create an order with product line items."""

    _definition = definitions.CREATE_ORDER_DEFINITION

    async def invoke(self, call: Call, input: CreateOrderInput) -> MutationAttempt[Order]:
        """Create an order with product line items."""
        name = "createOrder"
        empty = Order()
        if (
            not _signed_int(input.customer_id)
            or input.customer_id < 0
            or not input.line_items
            or any(
                not _positive(item.product_id) or not _positive(item.quantity) for item in input.line_items
            )
        ):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        fields: dict[str, Any] = {
            "line_items": [
                {"product_id": item.product_id, "quantity": item.quantity} for item in input.line_items
            ],
        }
        if input.customer_id:
            fields["customer_id"] = input.customer_id
        if input.status:
            fields["status"] = input.status
        return await _write(
            self._client,
            call,
            name,
            "POST",
            "/orders",
            fields,
            empty,
            "created",
            _complete_order,
            self._definition,
        )


class UpdateOrderOperation(_Mutation):
    """Replace an order status."""

    _definition = definitions.UPDATE_ORDER_DEFINITION

    async def invoke(self, call: Call, input: UpdateOrderInput) -> MutationAttempt[Order]:
        """Replace an order status."""
        name = "updateOrder"
        empty = Order()
        if not _positive(input.order_id):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        if not input.status:
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        fields = {"status": input.status}
        return await _write(
            self._client,
            call,
            name,
            "PUT",
            f"/orders/{input.order_id}",
            fields,
            empty,
            "updated",
            _complete_order,
        )


class ListCustomersOperation(_Query):
    """Read one customer page."""

    _definition = definitions.LIST_CUSTOMERS_DEFINITION

    async def invoke(self, call: Call, input: ListCustomersInput) -> QueryAttempt[CustomerPage]:
        """Read one customer page."""
        name = "listCustomers"
        empty = CustomerPage()
        query = _page_query(input.page, input.per_page)
        if query is None:
            return transport._failed(
                name, "defect", empty, FailureKind.VALIDATION, "invalid page or page size"
            )
        return await self._client.execute_read(
            call, name, "/customers", query, empty, "listed", _customer_page
        )


class GetCustomerOperation(_Query):
    """Read one customer by ID."""

    _definition = definitions.GET_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: GetCustomerInput) -> QueryAttempt[Customer]:
        """Read one customer by ID."""
        name = "getCustomer"
        empty = Customer()
        if not _positive(input.customer_id):
            return transport._failed(
                name, "defect", empty, FailureKind.VALIDATION, "resource ID must be positive"
            )
        return await self._client.execute_read(
            call, name, f"/customers/{input.customer_id}", {}, empty, "found", _complete_customer
        )


class CreateCustomerOperation(_Mutation):
    """CreateCustomer in WooCommerce."""

    _definition = definitions.CREATE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: CreateCustomerInput) -> MutationAttempt[Customer]:
        """CreateCustomer in WooCommerce."""
        name = "createCustomer"
        empty = Customer()
        if "@" not in input.email or not input.email.strip():
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        fields = {"email": input.email, "first_name": input.first_name, "last_name": input.last_name}
        return await _write(
            self._client,
            call,
            name,
            "POST",
            "/customers",
            fields,
            empty,
            "created",
            _complete_customer,
            self._definition,
        )


class UpdateCustomerOperation(_Mutation):
    """UpdateCustomer in WooCommerce."""

    _definition = definitions.UPDATE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: UpdateCustomerInput) -> MutationAttempt[Customer]:
        """UpdateCustomer in WooCommerce."""
        name = "updateCustomer"
        empty = Customer()
        if not _positive(input.customer_id):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        fields = {"first_name": input.first_name, "last_name": input.last_name}
        return await _write(
            self._client,
            call,
            name,
            "PUT",
            f"/customers/{input.customer_id}",
            fields,
            empty,
            "updated",
            _complete_customer,
        )


class DeleteCustomerOperation(_Mutation):
    """DeleteCustomer in WooCommerce."""

    _definition = definitions.DELETE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: DeleteCustomerInput) -> MutationAttempt[Customer]:
        """DeleteCustomer in WooCommerce."""
        name = "deleteCustomer"
        empty = Customer()
        if not _positive(input.customer_id):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        return await _write(
            self._client,
            call,
            name,
            "DELETE",
            f"/customers/{input.customer_id}?force=true",
            None,
            empty,
            "deleted",
            _complete_customer,
        )


class ListProductsOperation(_Query):
    """Read one product page."""

    _definition = definitions.LIST_PRODUCTS_DEFINITION

    async def invoke(self, call: Call, input: ListProductsInput) -> QueryAttempt[ProductPage]:
        """Read one product page."""
        name = "listProducts"
        empty = ProductPage()
        query = _page_query(input.page, input.per_page)
        if query is None:
            return transport._failed(
                name, "defect", empty, FailureKind.VALIDATION, "invalid page or page size"
            )
        return await self._client.execute_read(call, name, "/products", query, empty, "listed", _product_page)


class GetProductOperation(_Query):
    """Read one product by ID."""

    _definition = definitions.GET_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: GetProductInput) -> QueryAttempt[Product]:
        """Read one product by ID."""
        name = "getProduct"
        empty = Product()
        if not _positive(input.product_id):
            return transport._failed(
                name, "defect", empty, FailureKind.VALIDATION, "resource ID must be positive"
            )
        return await self._client.execute_read(
            call, name, f"/products/{input.product_id}", {}, empty, "found", _complete_product
        )


class CreateProductOperation(_Mutation):
    """CreateProduct in WooCommerce."""

    _definition = definitions.CREATE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: CreateProductInput) -> MutationAttempt[Product]:
        """CreateProduct in WooCommerce."""
        name = "createProduct"
        empty = Product()
        if not (input.name.strip() and input.sku.strip() and input.regular_price.strip()):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        fields = {
            "name": input.name,
            "sku": input.sku,
            "regular_price": input.regular_price,
            "type": "simple",
        }
        return await _write(
            self._client,
            call,
            name,
            "POST",
            "/products",
            fields,
            empty,
            "created",
            _complete_product,
            self._definition,
        )


class UpdateProductOperation(_Mutation):
    """UpdateProduct in WooCommerce."""

    _definition = definitions.UPDATE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: UpdateProductInput) -> MutationAttempt[Product]:
        """UpdateProduct in WooCommerce."""
        name = "updateProduct"
        empty = Product()
        if not _positive(input.product_id):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        if not (input.name.strip() and input.regular_price.strip()):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        fields = {"name": input.name, "regular_price": input.regular_price}
        return await _write(
            self._client,
            call,
            name,
            "PUT",
            f"/products/{input.product_id}",
            fields,
            empty,
            "updated",
            _complete_product,
        )


class DeleteProductOperation(_Mutation):
    """DeleteProduct in WooCommerce."""

    _definition = definitions.DELETE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: DeleteProductInput) -> MutationAttempt[Product]:
        """DeleteProduct in WooCommerce."""
        name = "deleteProduct"
        empty = Product()
        if not _positive(input.product_id):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        return await _write(
            self._client,
            call,
            name,
            "DELETE",
            f"/products/{input.product_id}?force=true",
            None,
            empty,
            "deleted",
            _complete_product,
        )


class DeleteOrderOperation(_Mutation):
    """Permanently delete an order."""

    _definition = definitions.DELETE_ORDER_DEFINITION

    async def invoke(self, call: Call, input: DeleteOrderInput) -> MutationAttempt[Order]:
        """Permanently delete an order."""
        name = "deleteOrder"
        empty = Order()
        if not _positive(input.order_id):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        return await _write(
            self._client,
            call,
            name,
            "DELETE",
            f"/orders/{input.order_id}?force=true",
            None,
            empty,
            "deleted",
            _complete_order,
        )


async def _write(
    client: transport.Client,
    call: Call,
    name: str,
    method: str,
    path: str,
    fields: dict[str, Any] | None,
    empty: Resource,
    success: str,
    decode: Callable[[Any], Resource],
    definition: MutationDefinition | None = None,
) -> MutationAttempt[Resource]:
    fence = None
    prior_sends = 0
    if definition is not None:
        try:
            fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return _write_branch(name, "defect", empty, FailureKind.LOCAL_DEFECT)
        decision = await fence.decide()
        prior_sends = decision.prior_send_upper_bound
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _write_retry(name, FailureKind.AVAILABILITY)
        if decision.marker and decision.marker.provider_id:
            provider_id = decision.marker.provider_id
            return await _read_back(client, call, name, path, provider_id, success, decode)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(empty, _write_failure(name, FailureKind.TRANSPORT), Receipt())

    headers = await client.authorize(call)
    if headers is None:
        if prior_sends:
            return _write_retry(name, FailureKind.AUTHENTICATION)
        if fence is not None:
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return _write_retry(name, FailureKind.AVAILABILITY)
        return _write_branch(name, "defect", empty, FailureKind.AUTHENTICATION)
    try:
        request = client.http_client.build_request(
            method, client.base_url + path, headers={"Accept": "application/json", **headers}, json=fields
        )
    except (httpx.HTTPError, ValueError, TypeError):
        if prior_sends and name != "createOrder":
            return _write_retry(name, FailureKind.LOCAL_DEFECT)
        return _write_branch(name, "defect", empty, FailureKind.LOCAL_DEFECT)

    async def send(_: datetime) -> _Exchange:
        return await _exchange(client, request)

    try:
        response = await fence.dispatch(send) if fence else await _exchange(client, request)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
        return _write_retry(name, FailureKind.AVAILABILITY)
    status = response.status
    if status in (429, 503):
        if not await _record_resend(fence):
            return _write_retry(name, FailureKind.AVAILABILITY)
        return _write_retry(
            name, FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY, response.retry_after
        )
    if not status or status == 408 or status >= 500:
        return _write_retry(name, FailureKind.AVAILABILITY)
    if not 200 <= status < 300:
        if prior_sends or not _definite_refusal(response):
            return _write_retry(name, FailureKind.AVAILABILITY)
        if not await _record_resend(fence):
            return _write_retry(name, FailureKind.AVAILABILITY)
        if status == 404 and name != "createOrder":
            return _write_branch(name, "notFound", empty, FailureKind.PROVIDER_REJECTION)
        kind = {401: FailureKind.AUTHENTICATION, 403: FailureKind.AUTHORIZATION}.get(
            status, FailureKind.PROVIDER_REJECTION
        )
        return _write_branch(name, "providerRejected", empty, kind)
    if response.body_failed:
        return _write_retry(name, FailureKind.RESPONSE_TOO_LARGE)
    try:
        resource = decode(json.loads(response.body))
    except (ValueError, TypeError):
        return _write_retry(name, FailureKind.PROTOCOL)
    if fence is not None:
        try:
            await fence.record_provider_id(str(resource.id))
        except CheckpointError:
            return _write_retry(name, FailureKind.AVAILABILITY)
    return MutationAttempt.branch_result(success, resource, Receipt())


async def _record_resend(fence: Fence | None) -> bool:
    if fence is not None:
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return False
    return True


async def _read_back(
    client: transport.Client,
    call: Call,
    name: str,
    collection: str,
    id_text: str,
    success: str,
    decode: Callable[[Any], Resource],
) -> MutationAttempt[Resource]:
    if not re.fullmatch(r"\+?0*[0-9]{1,19}", id_text):
        return _write_retry(name, FailureKind.PROTOCOL)
    identifier = int(id_text.lstrip("+0") or "0")
    if not _positive(identifier):
        return _write_retry(name, FailureKind.PROTOCOL)
    authorization = await client.authorize(call)
    if authorization is None:
        return _write_retry(name, FailureKind.AVAILABILITY)
    try:
        request = client.http_client.build_request(
            "GET", f"{client.base_url}{collection}/{id_text}", headers=authorization
        )
    except (httpx.HTTPError, ValueError):
        return _write_retry(name, FailureKind.LOCAL_DEFECT)
    request.headers.pop("Accept", None)
    response = await _exchange(client, request)
    if response.status in (0, 429) or response.status >= 500:
        return _write_retry(name, FailureKind.AVAILABILITY)
    if response.status != 200:
        return _write_retry(name, FailureKind.PROTOCOL)
    if response.body_failed:
        return _write_retry(name, FailureKind.AVAILABILITY)
    try:
        resource = decode(json.loads(response.body))
    except (ValueError, TypeError):
        return _write_retry(name, FailureKind.PROTOCOL)
    if resource.id != identifier:
        return _write_retry(name, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result(success, resource, Receipt())


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    body_failed: bool = False


async def _exchange(client: transport.Client, request: httpx.Request) -> _Exchange:
    try:
        response, _ = await send_traced(client.http_client, request)
    except ProviderTransportError:
        return _Exchange()
    try:
        result = _Exchange(
            status=response.status_code,
            retry_after=parse_retry_after(response.headers.get("retry-after", ""), datetime.now(UTC)),
        )
        if result.status in (408, 429) or result.status >= 500:
            return result
        try:
            body = await read_bounded_body(response, client.max_response_bytes)
        except (ProviderTransportError, BodyTooLargeError):
            return _Exchange(result.status, retry_after=result.retry_after, body_failed=True)
        return _Exchange(result.status, body, result.retry_after)
    finally:
        await response.aclose()


def _definite_refusal(response: _Exchange) -> bool:
    if response.body_failed or response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        envelope = transport._object(json.loads(response.body))
        if envelope.keys() - {"code", "message", "data"}:
            return False
        if (
            not transport._string(envelope, "code").strip()
            or not transport._string(envelope, "message").strip()
        ):
            return False
        if "data" not in envelope:
            return True
        data = transport._object(envelope["data"])
        status = data.get("status")
        return (
            not (data.keys() - {"status", "params", "details"})
            and type(status) is int
            and status == response.status
        )
    except (ValueError, TypeError):
        return False


def _page_query(page: int, per_page: int) -> dict[str, str] | None:
    if not _signed_int(page) or not _signed_int(per_page) or page < 0 or not 0 <= per_page <= 100:
        return None
    return {name: str(value) for name, value in (("page", page), ("per_page", per_page)) if value}


def _complete_order(value: Any) -> Order:
    return transport._decode_complete_order(value)


def _customer(value: Any) -> Customer:
    item = transport._object(value) if value is not None else {}
    identifier = item.get("id")
    if identifier is None:
        identifier = 0
    if not _signed_int(identifier):
        raise ValueError("invalid customer ID")
    return Customer(
        identifier, *(transport._string(item, field) for field in ("email", "first_name", "last_name"))
    )


def _product(value: Any) -> Product:
    item = transport._object(value) if value is not None else {}
    identifier = item.get("id")
    if identifier is None:
        identifier = 0
    if not _signed_int(identifier):
        raise ValueError("invalid product ID")
    return Product(
        identifier, *(transport._string(item, field) for field in ("name", "sku", "regular_price"))
    )


def _complete_customer(value: Any) -> Customer:
    item = _customer(value)
    if not _positive(item.id):
        raise ValueError("missing customer ID")
    return item


def _complete_product(value: Any) -> Product:
    item = _product(value)
    if not _positive(item.id):
        raise ValueError("missing product ID")
    return item


def _customer_page(value: Any) -> CustomerPage:
    if not isinstance(value, list):
        raise ValueError("expected customer page")
    return CustomerPage(tuple(_customer(item) for item in value))


def _product_page(value: Any) -> ProductPage:
    if not isinstance(value, list):
        raise ValueError("expected product page")
    return ProductPage(tuple(_product(item) for item in value))


def _signed_int(value: Any) -> TypeGuard[int]:
    return type(value) is int and -(1 << 63) <= value < 1 << 63


def _positive(value: Any) -> bool:
    return _signed_int(value) and value > 0


def _write_failure(name: str, kind: FailureKind) -> Failure:
    return Failure(kind, "woocommerce", name, f"WooCommerce {name} failed with {kind.value}")


def _write_branch(name: str, branch: str, empty: Resource, kind: FailureKind) -> MutationAttempt[Resource]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _write_failure(name, kind))


def _write_retry(name: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_write_failure(name, kind), delay)
