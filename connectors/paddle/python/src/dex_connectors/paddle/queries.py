# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Paddle resource queries with Go-compatible provider validation."""

from __future__ import annotations

import json
import re
from calendar import monthrange
from collections.abc import Callable
from typing import TYPE_CHECKING, Generic, TypeVar
from urllib.parse import parse_qs, unquote, urlencode, urlsplit

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from . import models
from ._generated import definitions

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


class _ResourceQuery(Generic[_Input, _Output]):
    def __init__(
        self, client: Client, definition: QueryDefinition, empty: Callable[[], _Output], branch: str
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._branch = branch

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return self._definition

    async def _read(
        self, call: Call, path: str, decode: Callable[[object], _Output]
    ) -> QueryAttempt[_Output]:
        if not path:
            return self._terminal("defect", FailureKind.VALIDATION, "Paddle query input is invalid")
        exchange = await self._client._get_path(call, path)
        if exchange.error == "credential":
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Paddle credentials are unavailable")
        if exchange.error == "request" or exchange.status in (408, 429) or exchange.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Paddle is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404 and self._branch == "found":
            return self._terminal("notFound", FailureKind.NOT_FOUND, "Paddle did not expose the resource")
        if exchange.status != 200:
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Paddle rejected the request"
            )
        if exchange.error:
            return self._terminal("invalidResponse", FailureKind.PROTOCOL, "Paddle returned invalid metadata")
        try:
            result = decode(json.loads(exchange.body))
        except (ValueError, TypeError):
            return self._terminal("invalidResponse", FailureKind.PROTOCOL, "Paddle returned invalid metadata")
        return QueryAttempt.branch_result(self._branch, result, Receipt())

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[_Output]:
        return QueryAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "paddle", self._definition.operation.operation_id, message)


_CATALOG_STATES = ("active", "archived")
_TRANSACTION_STATES = ("draft", "ready", "billed", "paid", "completed", "canceled", "past_due")
_SUBSCRIPTION_STATES = ("active", "canceled", "past_due", "paused", "trialing")
_TAX_CATEGORIES = (
    "digital-goods",
    "ebooks",
    "implementation-services",
    "professional-services",
    "saas",
    "software-programming-services",
    "standard",
    "training-services",
    "website-hosting",
)
_TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})"
    r"(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))"
)


def _valid_id(value: object, prefix: str) -> bool:
    return isinstance(value, str) and re.fullmatch(re.escape(prefix) + r"[a-z0-9]{26}", value) is not None


def _valid_email(value: str) -> bool:
    return 2 < len(value.encode()) <= 320 and value.count("@") == 1 and not any(c in value for c in " \r\n\t")


def _valid_code(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9]{1,32}", value) is not None


def _valid_timestamp(value: str) -> bool:
    match = _TIMESTAMP.fullmatch(value)
    if not match:
        return False
    year, month, day, hour, minute, second, zone_hour, zone_minute = (int(n or 0) for n in match.groups())
    return (
        1 <= month <= 12
        and 1 <= day <= monthrange(year, month)[1]
        and hour < 24
        and minute < 60
        and second < 60
        and zone_hour <= 24
        and zone_minute <= 60
    )


def _page_path(
    path: str,
    prefix: str,
    per_page: int,
    after: str,
    *,
    max_size: int = 200,
    filters: dict[str, str] | None = None,
) -> str:
    if type(per_page) is not int or not 1 <= per_page <= max_size or (after and not _valid_id(after, prefix)):
        return ""
    values = {"per_page": str(per_page), **(filters or {})}
    if after:
        values["after"] = after
    return f"{path}?{urlencode(sorted((k, v) for k, v in values.items() if v))}"


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("Paddle returned a non-object")
    return value


def _string(value: dict[str, object], key: str) -> str:
    field = value.get(key)
    if field is None:
        return ""
    if not isinstance(field, str):
        raise ValueError("Paddle returned a non-string")
    return field


def _resource_id(value: dict[str, object], prefix: str, expected: str, key: str = "id") -> str:
    identity = _string(value, key)
    if not _valid_id(identity, prefix) or (expected and identity != expected):
        raise ValueError("Paddle returned an invalid resource identity")
    return identity


def _status(value: dict[str, object], allowed: tuple[str, ...] = _CATALOG_STATES) -> str:
    status = _string(value, "status")
    if status not in allowed:
        raise ValueError("Paddle returned an invalid resource status")
    return status


def _page(raw: object, path: str, prefix: str) -> tuple[list[object], bool, str]:
    envelope = _object(raw)
    items = envelope.get("data")
    if not isinstance(items, list):
        raise ValueError("Paddle returned an invalid page")
    meta = _object(envelope.get("meta") if envelope.get("meta") is not None else {})
    value = _object(meta.get("pagination") if meta.get("pagination") is not None else {})
    has_more = value.get("has_more")
    if has_more is not None and type(has_more) is not bool:
        raise ValueError("Paddle returned an invalid pagination flag")
    next_url = _string(value, "next")
    if not has_more:
        return items, False, ""
    parts = urlsplit(next_url)
    cursor = parse_qs(parts.query, keep_blank_values=True).get("after", [""])[0]
    if unquote(parts.path) != path or not _valid_id(cursor, prefix):
        raise ValueError("Paddle returned an invalid next cursor")
    return items, True, cursor


def _customer(raw: object, expected: str = "") -> models.PaddleCustomer:
    data = _object(raw)
    email = _string(data, "email")
    if not _valid_email(email):
        raise ValueError("Paddle returned an invalid customer email")
    return models.PaddleCustomer(
        _resource_id(data, "ctm_", expected), email, _string(data, "name"), _status(data)
    )


def _discount(raw: object, expected: str = "") -> models.PaddleDiscount:
    data = _object(raw)
    description, kind, amount = (_string(data, key) for key in ("description", "type", "amount"))
    if not (description and kind and amount):
        raise ValueError("Paddle returned incomplete discount data")
    return models.PaddleDiscount(
        _resource_id(data, "dsc_", expected), _string(data, "code"), description, kind, amount, _status(data)
    )


def _product(raw: object, expected: str = "") -> models.PaddleProduct:
    data = _object(raw)
    name, category = _string(data, "name"), _string(data, "tax_category")
    if not name.strip() or len(name.encode()) > 200 or category not in _TAX_CATEGORIES:
        raise ValueError("Paddle returned invalid product details")
    return models.PaddleProduct(_resource_id(data, "pro_", expected), name, category, _status(data))


def _price(raw: object, expected: str = "") -> models.PaddlePrice:
    data = _object(raw)
    unit = _object(data.get("unit_price"))
    cycle = _object(data.get("billing_cycle") if data.get("billing_cycle") is not None else {})
    description, amount, currency = (
        _string(data, "description"),
        _string(unit, "amount"),
        _string(unit, "currency_code"),
    )
    interval = _string(cycle, "interval")
    frequency = cycle.get("frequency")
    if frequency is None:
        frequency = 0
    if (
        not 2 <= len(description.encode()) <= 500
        or not description.strip()
        or not re.fullmatch(r"[1-9][0-9]{0,15}", amount)
        or not re.fullmatch(r"[A-Z]{3}", currency)
        or type(frequency) is not int
        or not (
            interval == ""
            and frequency == 0
            or interval in ("day", "week", "month", "year")
            and 1 <= frequency <= 2**63 - 1
        )
    ):
        raise ValueError("Paddle returned invalid price details")
    return models.PaddlePrice(
        _resource_id(data, "pri_", expected),
        _resource_id(data, "pro_", "", "product_id"),
        description,
        amount,
        currency,
        _status(data),
        interval,
        frequency,
    )


def _subscription(raw: object, expected: str = "") -> models.PaddleSubscription:
    data = _object(raw)
    next_billed_at = _string(data, "next_billed_at")
    if data.get("next_billed_at") is not None and not _valid_timestamp(next_billed_at):
        raise ValueError("Paddle returned an invalid renewal time")
    return models.PaddleSubscription(
        _resource_id(data, "sub_", expected), _status(data, _SUBSCRIPTION_STATES), next_billed_at
    )


def _transaction(raw: object) -> models.TransactionStatus:
    data = _object(raw)
    currency = _string(data, "currency_code")
    if len(currency.encode()) != 3:
        raise ValueError("Paddle returned an invalid transaction currency")
    return models.TransactionStatus(
        _resource_id(data, "txn_", ""), _status(data, _TRANSACTION_STATES), currency
    )


class ListCustomersOperation(_ResourceQuery[models.ListCustomersInput, models.CustomerPage]):
    """List Paddle customers."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_CUSTOMERS_DEFINITION, models.CustomerPage, "listed")

    async def invoke(self, call: Call, input: models.ListCustomersInput) -> QueryAttempt[models.CustomerPage]:
        """Validate input and read bounded provider metadata."""
        if input.email and not (_valid_email(input.email)):
            return self._terminal("defect", FailureKind.VALIDATION, "Paddle query filter is invalid")
        path = _page_path("/customers", "ctm_", input.per_page, input.after, filters={"email": input.email})

        def decode(raw: object) -> models.CustomerPage:
            items, has_more, next_cursor = _page(raw, "/customers", "ctm_")
            return models.CustomerPage(tuple(_customer(item) for item in items), has_more, next_cursor)

        return await self._read(call, path, decode)


class GetCustomerOperation(_ResourceQuery[models.CustomerIDInput, models.PaddleCustomer]):
    """Read Paddle customer."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_CUSTOMER_DEFINITION, models.PaddleCustomer, "found")

    async def invoke(self, call: Call, input: models.CustomerIDInput) -> QueryAttempt[models.PaddleCustomer]:
        """Validate input and read bounded provider metadata."""
        identity = input.customer_id
        path = f"/customers/{identity}" if _valid_id(identity, "ctm_") else ""
        return await self._read(call, path, lambda raw: _customer(_object(raw).get("data"), identity))


class ListDiscountsOperation(_ResourceQuery[models.ListDiscountsInput, models.DiscountPage]):
    """List Paddle discounts."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_DISCOUNTS_DEFINITION, models.DiscountPage, "listed")

    async def invoke(self, call: Call, input: models.ListDiscountsInput) -> QueryAttempt[models.DiscountPage]:
        """Validate input and read bounded provider metadata."""
        if input.code and not (_valid_code(input.code)):
            return self._terminal("defect", FailureKind.VALIDATION, "Paddle query filter is invalid")
        path = _page_path("/discounts", "dsc_", input.per_page, input.after, filters={"code": input.code})

        def decode(raw: object) -> models.DiscountPage:
            items, has_more, next_cursor = _page(raw, "/discounts", "dsc_")
            return models.DiscountPage(tuple(_discount(item) for item in items), has_more, next_cursor)

        return await self._read(call, path, decode)


class GetDiscountOperation(_ResourceQuery[models.DiscountIDInput, models.PaddleDiscount]):
    """Read Paddle discount."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_DISCOUNT_DEFINITION, models.PaddleDiscount, "found")

    async def invoke(self, call: Call, input: models.DiscountIDInput) -> QueryAttempt[models.PaddleDiscount]:
        """Validate input and read bounded provider metadata."""
        identity = input.discount_id
        path = f"/discounts/{identity}" if _valid_id(identity, "dsc_") else ""
        return await self._read(call, path, lambda raw: _discount(_object(raw).get("data"), identity))


class ListProductsOperation(_ResourceQuery[models.ListProductsInput, models.ProductPage]):
    """List Paddle products."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_PRODUCTS_DEFINITION, models.ProductPage, "listed")

    async def invoke(self, call: Call, input: models.ListProductsInput) -> QueryAttempt[models.ProductPage]:
        """Validate input and read bounded provider metadata."""
        path = _page_path("/products", "pro_", input.per_page, input.after)

        def decode(raw: object) -> models.ProductPage:
            items, has_more, next_cursor = _page(raw, "/products", "pro_")
            return models.ProductPage(tuple(_product(item) for item in items), has_more, next_cursor)

        return await self._read(call, path, decode)


class GetProductOperation(_ResourceQuery[models.ProductIDInput, models.PaddleProduct]):
    """Read Paddle product."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_PRODUCT_DEFINITION, models.PaddleProduct, "found")

    async def invoke(self, call: Call, input: models.ProductIDInput) -> QueryAttempt[models.PaddleProduct]:
        """Validate input and read bounded provider metadata."""
        identity = input.product_id
        path = f"/products/{identity}" if _valid_id(identity, "pro_") else ""
        return await self._read(call, path, lambda raw: _product(_object(raw).get("data"), identity))


class ListPricesOperation(_ResourceQuery[models.ListPricesInput, models.PricePage]):
    """List Paddle prices."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_PRICES_DEFINITION, models.PricePage, "listed")

    async def invoke(self, call: Call, input: models.ListPricesInput) -> QueryAttempt[models.PricePage]:
        """Validate input and read bounded provider metadata."""
        if input.product_id and not (_valid_id(input.product_id, "pro_")):
            return self._terminal("defect", FailureKind.VALIDATION, "Paddle query filter is invalid")
        path = _page_path(
            "/prices", "pri_", input.per_page, input.after, filters={"product_id": input.product_id}
        )

        def decode(raw: object) -> models.PricePage:
            items, has_more, next_cursor = _page(raw, "/prices", "pri_")
            return models.PricePage(tuple(_price(item) for item in items), has_more, next_cursor)

        return await self._read(call, path, decode)


class GetPriceOperation(_ResourceQuery[models.PriceIDInput, models.PaddlePrice]):
    """Read Paddle price."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_PRICE_DEFINITION, models.PaddlePrice, "found")

    async def invoke(self, call: Call, input: models.PriceIDInput) -> QueryAttempt[models.PaddlePrice]:
        """Validate input and read bounded provider metadata."""
        identity = input.price_id
        path = f"/prices/{identity}" if _valid_id(identity, "pri_") else ""
        return await self._read(call, path, lambda raw: _price(_object(raw).get("data"), identity))


class ListTransactionsOperation(_ResourceQuery[models.ListTransactionsInput, models.TransactionPage]):
    """List Paddle transactions."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_TRANSACTIONS_DEFINITION, models.TransactionPage, "listed")

    async def invoke(
        self, call: Call, input: models.ListTransactionsInput
    ) -> QueryAttempt[models.TransactionPage]:
        """Validate input and read bounded provider metadata."""
        if input.status and input.status not in _TRANSACTION_STATES:
            return self._terminal("defect", FailureKind.VALIDATION, "Paddle query filter is invalid")
        path = _page_path(
            "/transactions",
            "txn_",
            input.per_page,
            input.after,
            filters={"status": input.status},
            max_size=30,
        )

        def decode(raw: object) -> models.TransactionPage:
            items, has_more, next_cursor = _page(raw, "/transactions", "txn_")
            return models.TransactionPage(tuple(_transaction(item) for item in items), has_more, next_cursor)

        return await self._read(call, path, decode)


class ListSubscriptionsOperation(_ResourceQuery[models.ListSubscriptionsInput, models.SubscriptionPage]):
    """List Paddle subscriptions."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_SUBSCRIPTIONS_DEFINITION, models.SubscriptionPage, "listed")

    async def invoke(
        self, call: Call, input: models.ListSubscriptionsInput
    ) -> QueryAttempt[models.SubscriptionPage]:
        """Validate input and read bounded provider metadata."""
        path = _page_path("/subscriptions", "sub_", input.per_page, input.after)

        def decode(raw: object) -> models.SubscriptionPage:
            items, has_more, next_cursor = _page(raw, "/subscriptions", "sub_")
            return models.SubscriptionPage(
                tuple(_subscription(item) for item in items), has_more, next_cursor
            )

        return await self._read(call, path, decode)


class GetSubscriptionOperation(_ResourceQuery[models.SubscriptionIDInput, models.PaddleSubscription]):
    """Read Paddle subscription."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_SUBSCRIPTION_DEFINITION, models.PaddleSubscription, "found")

    async def invoke(
        self, call: Call, input: models.SubscriptionIDInput
    ) -> QueryAttempt[models.PaddleSubscription]:
        """Validate input and read bounded provider metadata."""
        identity = input.subscription_id
        path = f"/subscriptions/{identity}" if _valid_id(identity, "sub_") else ""
        return await self._read(call, path, lambda raw: _subscription(_object(raw).get("data"), identity))
