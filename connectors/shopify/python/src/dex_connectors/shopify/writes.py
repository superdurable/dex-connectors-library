# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Shopify mutations with bounded creation and provider read-back."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Awaitable, Callable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Generic, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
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

from . import client as shopify_client
from ._generated.definitions import (
    CREATE_ORDER_DEFINITION,
    CREATE_PRODUCT_DEFINITION,
    DELETE_ORDER_DEFINITION,
    DELETE_PRODUCT_DEFINITION,
    UPDATE_ORDER_DEFINITION,
    UPDATE_PRODUCT_DEFINITION,
)
from .models import (
    CreateOrderInput,
    CreateProductInput,
    DeletedOrder,
    DeletedProduct,
    DeleteOrderInput,
    DeleteProductInput,
    Order,
    Product,
    UpdateOrderInput,
    UpdateProductInput,
)

if TYPE_CHECKING:
    from .client import Client

Output = TypeVar("Output")
Created = TypeVar("Created", Order, Product)


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Shopify client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Derive the stable receipt key from the Dex call ID."""
        return IdempotencyKey(str(call_id))


class CreateOrderOperation(_Mutation):
    """Create an unpaid order without sending a customer receipt."""

    _definition = CREATE_ORDER_DEFINITION

    async def invoke(self, call: Call, input: CreateOrderInput) -> MutationAttempt[Order]:
        """Create the order or recover it by looking up its Dex call marker."""
        if (
            not 1 <= len(input.line_items) <= 250
            or len(input.note.encode()) > 5000
            or len(input.tags.encode()) > 255
            or any(
                not item.title.strip() or not 1 <= item.quantity <= 100000 or not _valid_price(item.price)
                for item in input.line_items
            )
        ):
            return _branch(
                "createOrder", "defect", Order(), FailureKind.VALIDATION, "order line items are invalid"
            )
        payload = {
            "line_items": [asdict(item) for item in input.line_items],
            "note": input.note,
            "tags": input.tags,
            "note_attributes": [{"name": "dex_call_id", "value": str(call.idempotency_key)}],
            "send_receipt": False,
            "inventory_behaviour": "bypass",
        }
        return await _create(self.client, call, _ORDER_CREATION, payload)


class CreateProductOperation(_Mutation):
    """Create a Shopify product."""

    _definition = CREATE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: CreateProductInput) -> MutationAttempt[Product]:
        """Create the product or recover it by matching its call handle and tag."""
        fields = _product_fields(input)
        if not input.title or not _valid_product_fields(fields, update=False):
            return _branch(
                "createProduct", "defect", Product(), FailureKind.VALIDATION, "product fields are invalid"
            )
        fields = {key: value for key, value in fields.items() if value}
        fields["handle"] = _product_handle(call)
        marker = _product_tag(call)
        fields["tags"] = f"{input.tags}, {marker}" if input.tags else marker
        return await _create(self.client, call, _PRODUCT_CREATION, fields)


class UpdateOrderOperation(_Mutation):
    """Replace a Shopify order's note and tags."""

    _definition = UPDATE_ORDER_DEFINITION

    async def invoke(self, call: Call, input: UpdateOrderInput) -> MutationAttempt[Order]:
        """Repeat the same absolute field replacement on retry."""
        if (
            not shopify_client._positive_id(input.order_id)
            or len(input.note.encode()) > 5000
            or len(input.tags.encode()) > 255
        ):
            return _branch(
                "updateOrder", "defect", Order(), FailureKind.VALIDATION, "order update input is invalid"
            )
        return await _safe_write(
            self.client,
            call,
            "updateOrder",
            "PUT",
            f"/orders/{input.order_id}.json",
            {"order": {"id": input.order_id, "note": input.note, "tags": input.tags}},
            Order(),
            "updated",
            _order,
        )


class UpdateProductOperation(_Mutation):
    """Replace only the supplied Shopify product fields."""

    _definition = UPDATE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: UpdateProductInput) -> MutationAttempt[Product]:
        """Repeat the same selected field replacements on retry."""
        fields = _product_fields(input)
        if (
            not shopify_client._positive_id(input.product_id)
            or not fields
            or not _valid_product_fields(fields, update=True)
        ):
            return _branch(
                "updateProduct",
                "defect",
                Product(),
                FailureKind.VALIDATION,
                "product update fields are invalid",
            )
        return await _safe_write(
            self.client,
            call,
            "updateProduct",
            "PUT",
            f"/products/{input.product_id}.json",
            {"product": {"id": input.product_id, **fields}},
            Product(),
            "updated",
            _product,
        )


class DeleteOrderOperation(_Mutation):
    """Remove a Shopify order by ID."""

    _definition = DELETE_ORDER_DEFINITION

    async def invoke(self, call: Call, input: DeleteOrderInput) -> MutationAttempt[DeletedOrder]:
        """Delete the order and return its ID when Shopify confirms the deletion."""
        if not shopify_client._positive_id(input.order_id):
            return _branch(
                "deleteOrder", "defect", DeletedOrder(), FailureKind.VALIDATION, "order ID must be positive"
            )
        return await _safe_write(
            self.client,
            call,
            "deleteOrder",
            "DELETE",
            f"/orders/{input.order_id}.json",
            None,
            DeletedOrder(),
            "deleted",
            lambda _: DeletedOrder(input.order_id),
        )


class DeleteProductOperation(_Mutation):
    """Remove a Shopify product by ID."""

    _definition = DELETE_PRODUCT_DEFINITION

    async def invoke(self, call: Call, input: DeleteProductInput) -> MutationAttempt[DeletedProduct]:
        """Delete the product and return its ID when Shopify confirms the deletion."""
        if not shopify_client._positive_id(input.product_id):
            return _branch(
                "deleteProduct",
                "defect",
                DeletedProduct(),
                FailureKind.VALIDATION,
                "product ID must be positive",
            )
        return await _safe_write(
            self.client,
            call,
            "deleteProduct",
            "DELETE",
            f"/products/{input.product_id}.json",
            None,
            DeletedProduct(),
            "deleted",
            lambda _: DeletedProduct(input.product_id),
        )


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    body: bytes = b""
    delay: float = 0
    error: FailureKind | None = None


async def _exchange(
    client: Client, call: Call, method: str, path: str, payload: dict[str, Any] | None = None
) -> _Exchange:
    auth = await client.authorize(call)
    if auth is None:
        return _Exchange(error=FailureKind.AUTHENTICATION)
    headers = {"Accept": "application/json", **auth}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    request = client.http_client.build_request(method, client.base_url + path, headers=headers, json=payload)
    try:
        response, _ = await send_traced(client.http_client, request)
    except ProviderTransportError:
        return _Exchange(error=FailureKind.TRANSPORT)
    try:
        delay = parse_retry_after(response.headers.get("retry-after", ""), datetime.now(UTC))
        try:
            body = await read_bounded_body(response, client.max_response_bytes)
        except BodyTooLargeError:
            return _Exchange(response.status_code, delay=delay, error=FailureKind.RESPONSE_TOO_LARGE)
        except ProviderTransportError:
            return _Exchange(response.status_code, delay=delay, error=FailureKind.AVAILABILITY)
        return _Exchange(response.status_code, body, delay)
    finally:
        await response.aclose()


async def _safe_write(
    client: Client,
    call: Call,
    operation: str,
    method: str,
    path: str,
    payload: dict[str, Any] | None,
    empty: Output,
    success: str,
    decode: Callable[[bytes], Output],
) -> MutationAttempt[Output]:
    response = await _exchange(client, call, method, path, payload)
    status = response.status
    if response.error == FailureKind.AUTHENTICATION:
        return _branch(
            operation, "defect", empty, FailureKind.AUTHENTICATION, "Shopify credentials are unavailable"
        )
    if status == 429:
        return _retry(operation, FailureKind.RATE_LIMIT, "Shopify rate limited the write", response.delay)
    if status == 408 or status >= 500 or status == 0:
        return _retry(
            operation, FailureKind.AVAILABILITY, "Shopify write is temporarily unavailable", response.delay
        )
    if status != 200:
        if not _definite_refusal(response):
            return _retry(operation, FailureKind.TRANSPORT, "Shopify write outcome is unknown")
        if status == 404:
            return _branch(operation, "notFound", empty, FailureKind.NOT_FOUND, "resource was not found")
        return _branch(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Shopify rejected write with HTTP {status}",
        )
    if response.error == FailureKind.RESPONSE_TOO_LARGE:
        return _retry(operation, response.error, "Shopify response exceeded the configured limit")
    if response.error:
        return _retry(operation, FailureKind.AVAILABILITY, "Shopify response was interrupted")
    try:
        value = decode(response.body)
    except (ValueError, TypeError):
        return _retry(operation, FailureKind.PROTOCOL, "Shopify returned invalid JSON")
    return MutationAttempt.branch_result(success, value, _receipt(call))


@dataclass(frozen=True, slots=True)
class _Creation(Generic[Created]):
    resource: str
    definition: MutationDefinition
    empty: Created
    decode: Callable[[bytes], Created]
    read_marker: Callable[[Client, Call], Awaitable[Created | None]]


async def _create(
    client: Client, call: Call, creation: _Creation[Created], fields: dict[str, Any]
) -> MutationAttempt[Created]:
    resource = creation.resource
    operation = "create" + resource.title()
    empty = creation.empty
    try:
        fence = Fence(
            call, creation.definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
        )
    except ValueError:
        return _branch(
            operation,
            "defect",
            empty,
            FailureKind.LOCAL_DEFECT,
            f"{resource} dispatch fence could not be built",
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(
            operation, FailureKind.AVAILABILITY, f"{resource} dispatch checkpoint could not be trusted"
        )
    provider_id = decision.marker.provider_id if decision.marker else ""
    prior_sends = decision.prior_send_upper_bound
    if provider_id:
        if not shopify_client._numeric_id(provider_id):
            return _uncertain(operation, call, empty, f"created {resource} checkpoint is invalid")
        response = await _exchange(client, call, "GET", f"/{resource}s/{provider_id}.json")
        kind = FailureKind.AVAILABILITY
        if response.status == 200 and not response.error:
            try:
                value = creation.decode(response.body)
                if value.id == int(provider_id):
                    return MutationAttempt.branch_result("created", value, _receipt(call, provider_id))
            except (ValueError, TypeError):
                pass
            kind = FailureKind.PROTOCOL
        message = f"previously created {resource} could not be confirmed"
        if prior_sends < call.max_sends:
            return _retry(operation, kind, message)
        return _uncertain(operation, call, empty, message)
    if prior_sends:
        try:
            found: Created | None = await creation.read_marker(client, call)
        except (ValueError, TypeError):
            message = f"earlier {resource} creation could not be checked"
            if prior_sends < call.max_sends:
                return _retry(operation, FailureKind.AVAILABILITY, message)
            return _uncertain(operation, call, empty, message)
        if found is not None:
            return MutationAttempt.branch_result("created", found, _receipt(call, str(found.id)))
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _uncertain(operation, call, empty, f"an earlier {resource} creation may have succeeded")

    async def send(_: datetime) -> _Exchange:
        return await _exchange(client, call, "POST", f"/{resource}s.json", {resource: fields})

    try:
        response = await fence.dispatch(send)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _retry(operation, FailureKind.AVAILABILITY, f"{resource} request was not sent")
    except TimeoutError:
        response = _Exchange(error=FailureKind.TRANSPORT)
    if response.error == FailureKind.AUTHENTICATION:
        if not prior_sends:
            return _branch(
                operation, "defect", empty, FailureKind.AUTHENTICATION, "Shopify credentials are unavailable"
            )
        if prior_sends < call.max_sends:
            return _retry(
                operation,
                FailureKind.AUTHENTICATION,
                f"credentials are unavailable after an earlier possible {resource} creation",
            )
        return _uncertain(
            operation,
            call,
            empty,
            f"an earlier {resource} creation may have succeeded; credentials are unavailable",
        )
    if response.status in (429, 503):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            message = f"{resource} retry checkpoint failed"
            if resource == "order":
                return _uncertain(operation, call, empty, message)
            return _retry(operation, FailureKind.AVAILABILITY, message)
        return _retry(
            operation, FailureKind.AVAILABILITY, f"{resource} creation was not processed", response.delay
        )
    if response.error or response.status != 201 and not _definite_refusal(response):
        if prior_sends + 1 < call.max_sends:
            return _retry(operation, FailureKind.TRANSPORT, f"{resource} creation outcome is unknown")
        return _uncertain(
            operation, call, empty, f"{resource} creation outcome is unknown after bounded sends"
        )
    if response.status != 201:
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _retry(operation, FailureKind.AVAILABILITY, f"{resource} refusal checkpoint failed")
        if prior_sends:
            message = f"an earlier {resource} creation may have succeeded"
            if prior_sends < call.max_sends:
                return _retry(operation, FailureKind.TRANSPORT, message)
            return _uncertain(operation, call, empty, message)
        return _branch(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Shopify rejected {resource} creation",
        )
    try:
        value = creation.decode(response.body)
    except (ValueError, TypeError):
        message = f"created {resource} response could not be confirmed"
        if prior_sends + 1 < call.max_sends:
            return _retry(operation, FailureKind.PROTOCOL, message)
        return _uncertain(operation, call, empty, message)
    try:
        await fence.record_provider_id(str(value.id))
    except CheckpointError:
        return _retry(operation, FailureKind.AVAILABILITY, f"{resource} checkpoint failed")
    return MutationAttempt.branch_result("created", value, _receipt(call, str(value.id)))


async def _read_order_marker(client: Client, call: Call) -> Order | None:
    query = {
        "status": "any",
        "limit": "250",
        "fields": "id,name,financial_status,total_price,currency,note_attributes",
    }
    since_id = 0
    while True:
        page = await _marker_page(client, call, "orders", query)
        for raw in page:
            entry = shopify_client._object(raw)
            order = shopify_client._decode_order(entry)
            if order.id <= since_id:
                raise ValueError("order marker page did not advance")
            since_id = order.id
            attributes = entry.get("note_attributes") or []
            if not isinstance(attributes, list):
                raise ValueError("invalid note attributes")
            for attribute in attributes:
                attribute = shopify_client._object(attribute)
                if attribute.get("name") == "dex_call_id" and attribute.get("value") == str(
                    call.idempotency_key
                ):
                    return order
        if len(page) < 250:
            return None
        query["since_id"] = str(since_id)


async def _read_product_marker(client: Client, call: Call) -> Product | None:
    handle, tag = _product_handle(call), _product_tag(call)
    page = await _marker_page(client, call, "products", {"handle": handle, "limit": "250"})
    for value in page:
        product = shopify_client._decode_product(value)
        if (
            product.id > 0
            and product.handle == handle
            and tag in (entry.strip() for entry in product.tags.split(","))
        ):
            return product
    return None


async def _marker_page(client: Client, call: Call, collection: str, query: dict[str, str]) -> list[Any]:
    response = await _exchange(client, call, "GET", f"/{collection}.json?" + urlencode(sorted(query.items())))
    if response.status != 200 or response.error:
        raise ValueError("marker read failed")
    entries = shopify_client._object(json.loads(response.body)).get(collection)
    if not isinstance(entries, list):
        raise ValueError("invalid marker page")
    return entries


def _order(body: bytes) -> Order:
    return shopify_client._decode_order_envelope(json.loads(body), httpx.Headers())


def _product(body: bytes) -> Product:
    return shopify_client._decode_product_envelope(json.loads(body), httpx.Headers())


_ORDER_CREATION = _Creation("order", CREATE_ORDER_DEFINITION, Order(), _order, _read_order_marker)
_PRODUCT_CREATION = _Creation("product", CREATE_PRODUCT_DEFINITION, Product(), _product, _read_product_marker)


def _valid_price(price: str) -> bool:
    return (
        len(price) <= 20
        and re.fullmatch(r"\+?(?:[0-9](?:_?[0-9])*(?:\.(?:[0-9](?:_?[0-9])*)?)?|\.[0-9](?:_?[0-9])*)", price)
        is not None
    )


def _product_fields(input: CreateProductInput | UpdateProductInput) -> dict[str, str]:
    return {
        key: value
        for key, value in (
            ("title", input.title),
            ("body_html", input.body_html),
            ("vendor", input.vendor),
            ("product_type", input.product_type),
            ("tags", input.tags),
            ("status", input.status),
        )
        if value is not None
    }


def _valid_product_fields(fields: dict[str, str], *, update: bool) -> bool:
    if "title" in fields and not fields["title"].strip():
        return False
    status = fields.get("status")
    if status is not None and (status not in shopify_client._PRODUCT_STATUSES or update and not status):
        return False
    return all(
        len(value.encode()) <= (100000 if name == "body_html" else 255) for name, value in fields.items()
    )


def _product_handle(call: Call) -> str:
    return "dex-" + hashlib.sha256(str(call.idempotency_key).encode()).hexdigest()


def _product_tag(call: Call) -> str:
    return f"dex_call_id:{call.idempotency_key}"


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        body = shopify_client._object(json.loads(response.body))
        error = shopify_client._string(body, "error")
    except (ValueError, TypeError):
        return False
    errors = body.get("errors")
    return bool(error.strip()) or errors is not None and len(json.dumps(errors, separators=(",", ":"))) > 2


def _receipt(call: Call, provider_id: str = "") -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider="shopify",
        provider_object_id=provider_id,
    )


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "shopify", operation, message)


def _branch(
    operation: str, branch: str, empty: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind, message))


def _retry(operation: str, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _uncertain(operation: str, call: Call, empty: Output, message: str) -> MutationAttempt[Output]:
    return MutationAttempt.uncertain(
        empty, _failure(operation, FailureKind.TRANSPORT, message), _receipt(call)
    )
