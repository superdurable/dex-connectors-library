# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Razorpay resource reads and repeat-safe writes."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Generic, TypeVar
from urllib.parse import urlencode, urlsplit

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

from ._generated.definitions import (
    CANCEL_PAYMENT_LINK_DEFINITION,
    CAPTURE_PAYMENT_DEFINITION,
    CREATE_NORMAL_REFUND_DEFINITION,
    CREATE_ORDER_DEFINITION,
    CREATE_PAYMENT_LINK_DEFINITION,
    GET_ORDER_DEFINITION,
    GET_PAYMENT_LINK_DEFINITION,
    GET_REFUND_DEFINITION,
    LIST_ORDERS_DEFINITION,
    LIST_PAYMENT_LINKS_DEFINITION,
    LIST_PAYMENTS_DEFINITION,
    LIST_REFUNDS_DEFINITION,
)
from .client import Client, _decode_payment_document, _Exchange
from .models import (
    CancelPaymentLinkInput,
    CapturePaymentInput,
    CreateNormalRefundInput,
    CreateOrderInput,
    CreatePaymentLinkInput,
    GetOrderInput,
    GetPaymentLinkInput,
    GetRefundInput,
    ListOrdersInput,
    ListPaymentLinksInput,
    ListPaymentsInput,
    ListRefundsInput,
    OrderPage,
    OrderSummary,
    PaymentLinkPage,
    PaymentLinkSummary,
    PaymentPage,
    PaymentStatus,
    RefundPage,
    RefundStatus,
)

Input = TypeVar("Input")
Output = TypeVar("Output")
Item = TypeVar("Item")
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


class _ResourceQuery(Generic[Input, Output]):
    _contract: QueryDefinition
    _empty: Callable[[], Output]
    _path: Callable[[Input], str]
    _decode: Callable[[Any, Input], Output]
    _single = False

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Razorpay client is required")
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return self._contract

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        """Read a resource or page and apply the manifest branch policy."""
        operation = self._contract.operation.operation_id
        try:
            path = self._path(input)
        except ValueError:
            return self._branch(operation, "defect", FailureKind.VALIDATION)
        response = await self._client._request(call, "GET", path)
        if response.error == "credential":
            return self._branch(operation, "defect", FailureKind.AUTHENTICATION)
        if response.error == "request":
            return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT))
        if response.status == 429:
            return QueryAttempt.retry(_failure(operation, FailureKind.RATE_LIMIT), response.retry_after)
        if response.status == 408 or response.status >= 500:
            return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY), response.retry_after)
        if response.status == 404 and self._single:
            return self._branch(operation, "notFound", FailureKind.NOT_FOUND)
        if response.status != 200:
            return self._branch(operation, "providerRejected", FailureKind.PROVIDER_REJECTION)
        if response.error == "too_large":
            return self._branch(operation, "invalidResponse", FailureKind.RESPONSE_TOO_LARGE)
        if response.error:
            return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT))
        try:
            result = self._decode(json.loads(response.body), input)
        except ValueError:
            return self._branch(operation, "invalidResponse", FailureKind.PROTOCOL)
        return QueryAttempt.branch_result("found" if self._single else "listed", result, Receipt())

    def _branch(self, operation: str, branch: str, kind: FailureKind) -> QueryAttempt[Output]:
        return QueryAttempt.branch_result(branch, self._empty(), Receipt(), _failure(operation, kind))


@dataclass(frozen=True, slots=True)
class _Write(Generic[Output]):
    path: str
    payload: dict[str, Any] | None
    matches: Callable[[Output], bool]
    lookup: str = ""
    refund_key: str | None = None
    expected_id: str = ""


class _ResourceMutation(Generic[Input, Output]):
    _contract: MutationDefinition
    _empty: Callable[[], Output]
    _build: Callable[[Input, str], _Write[Output]]
    _decode: Callable[[Any], Output]
    _happy: str
    _resource: str

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Razorpay client is required")
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract."""
        return self._contract

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        """Derive stable receipt, reference, or refund request identity from the call."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        """Submit the write and verify the resulting resource."""
        operation = self._contract.operation.operation_id
        try:
            write = self._build(input, call.idempotency_key)
        except _InvalidCallKey:
            return self._branch(operation, "defect", FailureKind.LOCAL_DEFECT)
        except ValueError:
            return self._branch(operation, "defect", FailureKind.VALIDATION)
        body = None if write.payload is None else json.dumps(write.payload, separators=(",", ":")).encode()
        response = await self._client._request(call, "POST", write.path, body, write.refund_key)
        if response.error == "credential":
            return self._branch(operation, "defect", FailureKind.AUTHENTICATION)
        if response.error == "request":
            return _retry(operation, FailureKind.TRANSPORT)
        if response.status == 429:
            return _retry(operation, FailureKind.RATE_LIMIT, response.retry_after)
        if (
            response.status == 408
            or response.status >= 500
            or (response.status == 409 and self._resource == "refund")
        ):
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)

        refused = _is_definite_refusal(response)
        if response.status == 400 and write.lookup and self._should_recover(response, refused):
            return await self._recover(call, operation, write)
        success = response.status == 200 or (response.status == 201 and self._happy == "created")
        if not success:
            if refused:
                return self._branch(operation, "providerRejected", FailureKind.PROVIDER_REJECTION)
            return _retry(operation, FailureKind.TRANSPORT)
        if response.error == "too_large" and self._resource == "order":
            return _retry(operation, FailureKind.RESPONSE_TOO_LARGE)
        if response.error:
            return _retry(operation, FailureKind.TRANSPORT)
        try:
            result = self._decode(json.loads(response.body))
            if not write.matches(result):
                raise ValueError("write response differs from request")
        except ValueError:
            return _retry(operation, FailureKind.PROTOCOL)
        return MutationAttempt.branch_result(self._happy, result, Receipt())

    def _should_recover(self, response: _Exchange, refused: bool) -> bool:
        if self._resource in ("capture", "cancel"):
            return refused
        if response.error:
            return False
        description = _refusal_description(response.body)
        if self._resource == "order":
            return "duplicate" in description
        return "reference" in description and ("duplicate" in description or "already" in description)

    async def _recover(self, call: Call, operation: str, write: _Write[Output]) -> MutationAttempt[Output]:
        response = await self._client._request(call, "GET", write.lookup)
        if response.error or response.status in (408, 429) or response.status >= 500:
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        if response.status != 200:
            if self._resource == "cancel":
                return self._branch(operation, "providerRejected", FailureKind.PROVIDER_REJECTION)
            return _retry(operation, FailureKind.AVAILABILITY)
        try:
            document = json.loads(response.body)
            if self._resource == "order":
                _, items = _collection(document)
                for item in items:
                    try:
                        result = self._decode(item)
                    except ValueError:
                        continue
                    if write.matches(result):
                        return MutationAttempt.branch_result(self._happy, result, Receipt())
                return _retry(operation, FailureKind.AVAILABILITY)
            if self._resource == "link":
                links = [self._decode(item) for item in _link_items(document)]
                for result in links:
                    if write.matches(result):
                        return MutationAttempt.branch_result(self._happy, result, Receipt())
                return _retry(operation, FailureKind.AVAILABILITY)
            result = self._decode(document)
            if write.expected_id and (
                not isinstance(result, PaymentStatus) or result.id != write.expected_id
            ):
                raise ValueError("capture lookup returned a different payment")
        except ValueError:
            return _retry(operation, FailureKind.PROTOCOL)
        if write.matches(result):
            return MutationAttempt.branch_result(self._happy, result, Receipt())
        return self._branch(operation, "providerRejected", FailureKind.PROVIDER_REJECTION)

    def _branch(self, operation: str, branch: str, kind: FailureKind) -> MutationAttempt[Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), _failure(operation, kind))


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "razorpay", operation, "Razorpay " + kind.value.lower().replace("_", " "))


def _retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), delay)


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected an object")
    return value


def _text(document: dict[str, Any], field: str) -> str:
    value = document.get(field)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected a string")
    return value


def _integer(value: Any) -> int:
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise ValueError("expected a signed 64-bit integer")
    return value


def _amount(value: Any) -> int:
    amount = _integer(value)
    if amount <= 0:
        raise ValueError("expected a positive amount")
    return amount


def _status(document: dict[str, Any]) -> str:
    status = _text(document, "status")
    if not status:
        raise ValueError("missing status")
    return status


def _currency(value: str) -> str:
    if re.fullmatch(r"[A-Z]{3}", value) is None:
        raise ValueError("expected an uppercase currency code")
    return value


def _id(value: str, prefix: str) -> str:
    if re.fullmatch(prefix + r"_[A-Za-z0-9]{6,64}", value) is None:
        raise ValueError("invalid resource ID")
    return value


def _order(value: Any) -> OrderSummary:
    data = _object(value)
    if data.get("entity") != "order":
        raise ValueError("expected an order")
    return OrderSummary(
        _id(_text(data, "id"), "order"),
        _status(data),
        _amount(data.get("amount")),
        _currency(_text(data, "currency")),
        _text(data, "receipt"),
    )


def _refund(value: Any) -> RefundStatus:
    data = _object(value)
    if data.get("entity") != "refund":
        raise ValueError("expected a refund")
    return RefundStatus(
        _id(_text(data, "id"), "rfnd"),
        _id(_text(data, "payment_id"), "pay"),
        _status(data),
        _amount(data.get("amount")),
        _currency(_text(data, "currency")),
    )


def _payment(value: Any) -> PaymentStatus:
    data = _object(value)
    return _decode_payment_document(data, _id(_text(data, "id"), "pay"))


def _link(value: Any) -> PaymentLinkSummary:
    data = _object(value)
    upi = data.get("upi_link")
    if upi is not None and upi is not False:
        raise ValueError("expected a standard payment link")
    url = _text(data, "short_url")
    if not url.startswith("https://") or not urlsplit(url).netloc:
        raise ValueError("invalid payment link URL")
    return PaymentLinkSummary(
        _id(_text(data, "id"), "plink"),
        _status(data),
        _amount(data.get("amount")),
        _currency(_text(data, "currency")),
        _text(data, "reference_id"),
        url,
    )


def _identity(value: Item, expected: str, identifier: str) -> Item:
    if expected != identifier:
        raise ValueError("provider returned a different ID")
    return value


def _get_order(value: Any, input: GetOrderInput) -> OrderSummary:
    result = _order(value)
    return _identity(result, input.order_id, result.id)


def _get_refund(value: Any, input: GetRefundInput) -> RefundStatus:
    result = _refund(value)
    return _identity(result, input.refund_id, result.id)


def _get_link(value: Any, input: GetPaymentLinkInput) -> PaymentLinkSummary:
    result = _link(value)
    return _identity(result, input.payment_link_id, result.id)


def _collection(value: Any) -> tuple[dict[str, Any], list[Any]]:
    document = _object(value)
    if document.get("entity") != "collection":
        raise ValueError("expected a provider collection")
    items = document.get("items")
    if items is None:
        return document, []
    if not isinstance(items, list):
        raise ValueError("expected collection items")
    return document, items


def _page(value: Any, limit: int, decode: Callable[[Any], Item]) -> tuple[tuple[Item, ...], int]:
    document, items = _collection(value)
    raw_count = document.get("count")
    count = _integer(0 if raw_count is None else raw_count)
    if count < 0 or len(items) > limit:
        raise ValueError("invalid provider page")
    return tuple(decode(item) for item in items), count


def _page_path(resource: str, count: int, skip: int) -> str:
    if not 1 <= _integer(count) <= 100 or _integer(skip) < 0:
        raise ValueError("invalid pagination")
    return resource + "?" + urlencode({"count": count, "skip": skip})


def _links_path(reference: str) -> str:
    if len(reference.encode()) > 40 or "\r" in reference or "\n" in reference:
        raise ValueError("invalid link reference")
    return "/payment_links?" + urlencode({"reference_id": reference}) if reference else "/payment_links"


def _link_items(value: Any) -> list[Any]:
    links = _object(value).get("payment_links")
    if not isinstance(links, list):
        raise ValueError("invalid payment links")
    return links


def _error_fields(body: bytes) -> tuple[str, str]:
    try:
        envelope = _object(json.loads(body))
        error = _object(envelope.get("error"))
        return _text(error, "code"), _text(error, "description")
    except ValueError:
        return "", ""


def _is_definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    return any(field.strip() for field in _error_fields(response.body))


def _refusal_description(body: bytes) -> str:
    try:
        return _text(_object(_object(json.loads(body)).get("error")), "description").lower()
    except ValueError:
        return ""


class _InvalidCallKey(ValueError):
    """A stable provider reference cannot be derived from the Dex call."""


def _reference(call_key: str) -> str:
    result = "dex_" + call_key.replace("-", "")
    if len(result.encode()) != 36:
        raise _InvalidCallKey("invalid Dex call key")
    return result


def _create_order(input: CreateOrderInput, key: str) -> _Write[OrderSummary]:
    amount, currency = _amount(input.amount), _currency(input.currency_code)
    receipt = _reference(key)
    payload = {"amount": amount, "currency": currency, "receipt": receipt}
    lookup = "/orders?" + urlencode({"receipt": receipt, "count": 100})
    return _Write(
        "/orders",
        payload,
        lambda result: (
            result.receipt == receipt and result.amount == amount and result.currency_code == currency
        ),
        lookup,
    )


def _create_link(input: CreatePaymentLinkInput, key: str) -> _Write[PaymentLinkSummary]:
    amount, currency = _amount(input.amount), _currency(input.currency_code)
    reference = _reference(key)
    payload = {
        "amount": amount,
        "currency": currency,
        "reference_id": reference,
        "notify": {"sms": False, "email": False},
    }
    return _Write(
        "/payment_links",
        payload,
        lambda result: (
            result.reference_id == reference and result.amount == amount and result.currency_code == currency
        ),
        _links_path(reference),
    )


def _cancel_link(input: CancelPaymentLinkInput, key: str) -> _Write[PaymentLinkSummary]:
    identity = _id(input.payment_link_id, "plink")
    path = "/payment_links/" + identity
    return _Write(
        path + "/cancel", None, lambda result: result.id == identity and result.status == "cancelled", path
    )


def _capture(input: CapturePaymentInput, key: str) -> _Write[PaymentStatus]:
    identity = _id(input.payment_id, "pay")
    amount, currency = _amount(input.amount), _currency(input.currency_code)
    path = "/payments/" + identity
    return _Write(
        path + "/capture",
        {"amount": amount, "currency": currency},
        lambda result: (
            result.id == identity
            and result.status == "captured"
            and result.amount == amount
            and result.currency_code == currency
        ),
        path,
        expected_id=identity,
    )


def _create_refund(input: CreateNormalRefundInput, key: str) -> _Write[RefundStatus]:
    identity, amount = _id(input.payment_id, "pay"), _amount(input.amount)
    return _Write(
        "/payments/" + identity + "/refund",
        {"amount": amount},
        lambda result: result.payment_id == identity and result.amount == amount,
        refund_key=key,
    )


class ListPaymentLinksOperation(_ResourceQuery[ListPaymentLinksInput, PaymentLinkPage]):
    """List standard payment links."""

    _contract = LIST_PAYMENT_LINKS_DEFINITION
    _empty = staticmethod(PaymentLinkPage)
    _path = staticmethod(lambda input: _links_path(input.reference_id))
    _decode = staticmethod(
        lambda value, _input: PaymentLinkPage(tuple(_link(item) for item in _link_items(value)))
    )


class GetPaymentLinkOperation(_ResourceQuery[GetPaymentLinkInput, PaymentLinkSummary]):
    """Read one standard payment link."""

    _contract = GET_PAYMENT_LINK_DEFINITION
    _empty = staticmethod(PaymentLinkSummary)
    _path = staticmethod(lambda input: "/payment_links/" + _id(input.payment_link_id, "plink"))
    _single = True
    _decode = staticmethod(_get_link)


class CreatePaymentLinkOperation(_ResourceMutation[CreatePaymentLinkInput, PaymentLinkSummary]):
    """Create a standard payment link without notifications."""

    _contract = CREATE_PAYMENT_LINK_DEFINITION
    _empty = staticmethod(PaymentLinkSummary)
    _build = staticmethod(_create_link)
    _happy = "created"
    _resource = "link"
    _decode = staticmethod(_link)


class CancelPaymentLinkOperation(_ResourceMutation[CancelPaymentLinkInput, PaymentLinkSummary]):
    """Cancel one standard payment link."""

    _contract = CANCEL_PAYMENT_LINK_DEFINITION
    _empty = staticmethod(PaymentLinkSummary)
    _build = staticmethod(_cancel_link)
    _happy = "cancelled"
    _resource = "cancel"
    _decode = staticmethod(_link)


class ListRefundsOperation(_ResourceQuery[ListRefundsInput, RefundPage]):
    """List a page of refunds."""

    _contract = LIST_REFUNDS_DEFINITION
    _empty = staticmethod(RefundPage)
    _path = staticmethod(lambda input: _page_path("/refunds", input.count, input.skip))
    _decode = staticmethod(lambda value, input: RefundPage(*_page(value, input.count, _refund)))


class GetRefundOperation(_ResourceQuery[GetRefundInput, RefundStatus]):
    """Read one refund."""

    _contract = GET_REFUND_DEFINITION
    _empty = staticmethod(RefundStatus)
    _path = staticmethod(lambda input: "/refunds/" + _id(input.refund_id, "rfnd"))
    _single = True
    _decode = staticmethod(_get_refund)


class CreateNormalRefundOperation(_ResourceMutation[CreateNormalRefundInput, RefundStatus]):
    """Create an idempotent normal refund."""

    _contract = CREATE_NORMAL_REFUND_DEFINITION
    _empty = staticmethod(RefundStatus)
    _build = staticmethod(_create_refund)
    _happy = "created"
    _resource = "refund"
    _decode = staticmethod(_refund)


class ListPaymentsOperation(_ResourceQuery[ListPaymentsInput, PaymentPage]):
    """List a page of payments."""

    _contract = LIST_PAYMENTS_DEFINITION
    _empty = staticmethod(PaymentPage)
    _path = staticmethod(lambda input: _page_path("/payments", input.count, input.skip))
    _decode = staticmethod(lambda value, input: PaymentPage(*_page(value, input.count, _payment)))


class CapturePaymentOperation(_ResourceMutation[CapturePaymentInput, PaymentStatus]):
    """Capture a payment for its authorized amount."""

    _contract = CAPTURE_PAYMENT_DEFINITION
    _empty = staticmethod(PaymentStatus)
    _build = staticmethod(_capture)
    _happy = "captured"
    _resource = "capture"
    _decode = staticmethod(_payment)


class ListOrdersOperation(_ResourceQuery[ListOrdersInput, OrderPage]):
    """List a page of orders."""

    _contract = LIST_ORDERS_DEFINITION
    _empty = staticmethod(OrderPage)
    _path = staticmethod(lambda input: _page_path("/orders", input.count, input.skip))
    _decode = staticmethod(lambda value, input: OrderPage(*_page(value, input.count, _order)))


class GetOrderOperation(_ResourceQuery[GetOrderInput, OrderSummary]):
    """Read one order."""

    _contract = GET_ORDER_DEFINITION
    _empty = staticmethod(OrderSummary)
    _path = staticmethod(lambda input: "/orders/" + _id(input.order_id, "order"))
    _single = True
    _decode = staticmethod(_get_order)


class CreateOrderOperation(_ResourceMutation[CreateOrderInput, OrderSummary]):
    """Create or recover an order by receipt."""

    _contract = CREATE_ORDER_DEFINITION
    _empty = staticmethod(OrderSummary)
    _build = staticmethod(_create_order)
    _happy = "created"
    _resource = "order"
    _decode = staticmethod(_order)
