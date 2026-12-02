# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Repeat-safe Paddle Billing mutations."""

from __future__ import annotations

import json
import re
from calendar import timegm
from collections.abc import Callable
from time import time_ns
from typing import TYPE_CHECKING, Generic, TypeVar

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

from . import models
from ._generated import definitions
from .client import _decode_transaction, _Exchange
from .queries import (
    _TIMESTAMP,
    _customer,
    _discount,
    _object,
    _price,
    _product,
    _subscription,
    _valid_email,
    _valid_id,
    _valid_timestamp,
)

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar(
    "_Output",
    bound=models.PaddleCustomer
    | models.PaddleDiscount
    | models.PaddleProduct
    | models.PaddlePrice
    | models.TransactionStatus
    | models.PaddleSubscription,
)
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_DIGITS = r"[0-9](?:_?[0-9])*"
_HEX = r"[a-f0-9](?:_?[a-f0-9])*"
_PERCENTAGE = re.compile(
    rf"[+-]?(?:(?:{_DIGITS}(?:\.(?:{_DIGITS})?)?|\.{_DIGITS})(?:e[+-]?{_DIGITS})?"
    rf"|0x_?(?:{_HEX}(?:\.(?:{_HEX})?)?|\.{_HEX})p[+-]?{_DIGITS})",
    re.IGNORECASE,
)


class _Mutation(Generic[_Input, _Output]):
    def __init__(
        self, client: Client, definition: MutationDefinition, empty: Callable[[], _Output], branch: str
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._branch = branch

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation definition."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Preserve the same logical call ID across retries."""
        return IdempotencyKey(call_id)

    async def _replace(
        self,
        call: Call,
        path: str,
        payload: dict[str, object],
        decode: Callable[[bytes], _Output],
        *,
        status: str = "",
        matches: Callable[[_Output], bool] | None = None,
    ) -> MutationAttempt[_Output]:
        exchange = await self._client._request(call, "PATCH", path, payload)
        if exchange.error == "credential":
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Paddle credentials are invalid")
        if exchange.error == "request" or exchange.status in (429, 408) or exchange.status >= 500:
            return self._retry(FailureKind.AVAILABILITY, "Paddle update is unavailable", exchange.retry_after)
        if exchange.status != 200:
            if _definite_refusal(exchange):
                if exchange.status == 404:
                    return self._terminal(
                        "notFound", FailureKind.NOT_FOUND, "Paddle did not expose the resource"
                    )
                return self._terminal(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "Paddle rejected the write"
                )
            return self._retry(
                FailureKind.TRANSPORT, "Paddle did not confirm the write", exchange.retry_after
            )
        try:
            if exchange.error or any(
                key.lower() == "error" and value is not None
                for key, value in _object(json.loads(exchange.body)).items()
            ):
                raise ValueError("Paddle returned a contradictory or incomplete write response")
            value = decode(exchange.body)
            if (status and value.status != status) or (matches is not None and not matches(value)):
                raise ValueError("Paddle did not confirm the requested state")
        except (TypeError, ValueError):
            return self._retry(FailureKind.PROTOCOL, "Paddle returned an invalid write response")
        return MutationAttempt.branch_result(self._branch, value, Receipt(provider_object_id=value.id))

    def _invalid(self) -> MutationAttempt[_Output]:
        return self._terminal("defect", FailureKind.VALIDATION, "Paddle mutation input is invalid")

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "paddle", self._definition.operation.operation_id, message)


def _definite_refusal(exchange: _Exchange) -> bool:
    if exchange.error or exchange.status not in _REFUSAL_STATUSES:
        return False
    try:
        envelope = _object(json.loads(exchange.body))
        fields = {key.lower(): value for key, value in envelope.items()}
        error = {key.lower(): value for key, value in _object(fields.get("error")).items()}
        detail = error.get("detail")
        return "data" not in fields and isinstance(detail, str) and bool(detail.strip())
    except (TypeError, ValueError):
        return False


def _valid_percentage(value: str) -> bool:
    if len(value) > 8 or not _PERCENTAGE.fullmatch(value):
        return False
    amount = value.replace("_", "")
    try:
        converted = float.fromhex(amount) if "x" in amount.lower() else float(amount)
    except (ValueError, OverflowError):
        return False
    return 0.01 <= converted <= 100


def _future_billing_date(value: str) -> bool:
    if not _valid_timestamp(value):
        return False
    match = _TIMESTAMP.fullmatch(value)
    assert match is not None
    year, month, day, hour, minute, second, zone_hour, zone_minute = (int(n or 0) for n in match.groups())
    if year < 1:
        return False
    fraction = re.search(r"[.,]([0-9]+)", value)
    nanoseconds = int(fraction[1][:9].ljust(9, "0")) if fraction else 0
    offset = (zone_hour * 60 + zone_minute) * 60
    if "-" in value[10:]:
        offset = -offset
    timestamp = timegm((year, month, day, hour, minute, second)) - offset
    return timestamp * 10**9 + nanoseconds > time_ns() + 1800 * 10**9


class UpdateCustomerOperation(_Mutation[models.UpdateCustomerInput, models.PaddleCustomer]):
    """Update a Paddle customer."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_CUSTOMER_DEFINITION, models.PaddleCustomer, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateCustomerInput
    ) -> MutationAttempt[models.PaddleCustomer]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.customer_id
        if (
            not _valid_id(identity, "ctm_")
            or not _valid_email(input.email)
            or len(input.name.encode()) > 1024
        ):
            return self._invalid()
        payload: dict[str, object] = {"email": input.email, "name": input.name}
        return await self._replace(
            call,
            f"/customers/{identity}",
            payload,
            lambda body: _customer(_object(json.loads(body)).get("data"), identity),
        )


class ArchiveCustomerOperation(_Mutation[models.CustomerIDInput, models.PaddleCustomer]):
    """Archive a Paddle customer."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.ARCHIVE_CUSTOMER_DEFINITION, models.PaddleCustomer, "archived")

    async def invoke(
        self, call: Call, input: models.CustomerIDInput
    ) -> MutationAttempt[models.PaddleCustomer]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.customer_id
        if not _valid_id(identity, "ctm_"):
            return self._invalid()
        payload: dict[str, object] = {"status": "archived"}
        return await self._replace(
            call,
            f"/customers/{identity}",
            payload,
            lambda body: _customer(_object(json.loads(body)).get("data"), identity),
            status="archived",
        )


class UpdateDiscountOperation(_Mutation[models.UpdateDiscountInput, models.PaddleDiscount]):
    """Update a Paddle discount."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_DISCOUNT_DEFINITION, models.PaddleDiscount, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateDiscountInput
    ) -> MutationAttempt[models.PaddleDiscount]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.discount_id
        if (
            not _valid_id(identity, "dsc_")
            or not input.description.strip()
            or len(input.description.encode()) > 500
            or not _valid_percentage(input.amount)
        ):
            return self._invalid()
        payload: dict[str, object] = {"description": input.description, "amount": input.amount}
        return await self._replace(
            call,
            f"/discounts/{identity}",
            payload,
            lambda body: _discount(_object(json.loads(body)).get("data"), identity),
        )


class ArchiveDiscountOperation(_Mutation[models.DiscountIDInput, models.PaddleDiscount]):
    """Archive a Paddle discount."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.ARCHIVE_DISCOUNT_DEFINITION, models.PaddleDiscount, "archived")

    async def invoke(
        self, call: Call, input: models.DiscountIDInput
    ) -> MutationAttempt[models.PaddleDiscount]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.discount_id
        if not _valid_id(identity, "dsc_"):
            return self._invalid()
        payload: dict[str, object] = {"status": "archived"}
        return await self._replace(
            call,
            f"/discounts/{identity}",
            payload,
            lambda body: _discount(_object(json.loads(body)).get("data"), identity),
            status="archived",
        )


class UpdateProductOperation(_Mutation[models.UpdateProductInput, models.PaddleProduct]):
    """Update a Paddle product."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_PRODUCT_DEFINITION, models.PaddleProduct, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateProductInput
    ) -> MutationAttempt[models.PaddleProduct]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.product_id
        if (
            not _valid_id(identity, "pro_")
            or not input.name.strip()
            or len(input.name.encode()) > 200
            or len(input.description.encode()) > 2048
        ):
            return self._invalid()
        payload: dict[str, object] = {"name": input.name, "description": input.description}
        return await self._replace(
            call,
            f"/products/{identity}",
            payload,
            lambda body: _product(_object(json.loads(body)).get("data"), identity),
        )


class ArchiveProductOperation(_Mutation[models.ProductIDInput, models.PaddleProduct]):
    """Archive a Paddle product."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.ARCHIVE_PRODUCT_DEFINITION, models.PaddleProduct, "archived")

    async def invoke(self, call: Call, input: models.ProductIDInput) -> MutationAttempt[models.PaddleProduct]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.product_id
        if not _valid_id(identity, "pro_"):
            return self._invalid()
        payload: dict[str, object] = {"status": "archived"}
        return await self._replace(
            call,
            f"/products/{identity}",
            payload,
            lambda body: _product(_object(json.loads(body)).get("data"), identity),
            status="archived",
        )


class UpdatePriceOperation(_Mutation[models.UpdatePriceInput, models.PaddlePrice]):
    """Update a Paddle price."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_PRICE_DEFINITION, models.PaddlePrice, "updated")

    async def invoke(self, call: Call, input: models.UpdatePriceInput) -> MutationAttempt[models.PaddlePrice]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.price_id
        if (
            not _valid_id(identity, "pri_")
            or not 2 <= len(input.description.encode()) <= 500
            or not input.description.strip()
            or not re.fullmatch(r"[1-9][0-9]{0,15}", input.amount)
            or not re.fullmatch(r"[A-Z]{3}", input.currency_code)
        ):
            return self._invalid()
        payload: dict[str, object] = {
            "description": input.description,
            "unit_price": {"amount": input.amount, "currency_code": input.currency_code},
        }
        return await self._replace(
            call,
            f"/prices/{identity}",
            payload,
            lambda body: _price(_object(json.loads(body)).get("data"), identity),
        )


class ArchivePriceOperation(_Mutation[models.PriceIDInput, models.PaddlePrice]):
    """Archive a Paddle price."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.ARCHIVE_PRICE_DEFINITION, models.PaddlePrice, "archived")

    async def invoke(self, call: Call, input: models.PriceIDInput) -> MutationAttempt[models.PaddlePrice]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.price_id
        if not _valid_id(identity, "pri_"):
            return self._invalid()
        payload: dict[str, object] = {"status": "archived"}
        return await self._replace(
            call,
            f"/prices/{identity}",
            payload,
            lambda body: _price(_object(json.loads(body)).get("data"), identity),
            status="archived",
        )


class UpdateTransactionOperation(_Mutation[models.UpdateTransactionInput, models.TransactionStatus]):
    """Update a Paddle transaction."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.UPDATE_TRANSACTION_DEFINITION, models.TransactionStatus, "updated"
        )

    async def invoke(
        self, call: Call, input: models.UpdateTransactionInput
    ) -> MutationAttempt[models.TransactionStatus]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.transaction_id
        if (
            not _valid_id(identity, "txn_")
            or not _valid_id(input.customer_id, "ctm_")
            or not _valid_id(input.address_id, "add_")
        ):
            return self._invalid()
        payload: dict[str, object] = {"customer_id": input.customer_id, "address_id": input.address_id}
        return await self._replace(
            call,
            f"/transactions/{identity}",
            payload,
            lambda body: _decode_transaction(body, identity),
        )


class CancelTransactionOperation(_Mutation[models.GetTransactionInput, models.TransactionStatus]):
    """Cancel a Paddle transaction."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.CANCEL_TRANSACTION_DEFINITION, models.TransactionStatus, "canceled"
        )

    async def invoke(
        self, call: Call, input: models.GetTransactionInput
    ) -> MutationAttempt[models.TransactionStatus]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.transaction_id
        if not _valid_id(identity, "txn_"):
            return self._invalid()
        payload: dict[str, object] = {"status": "canceled"}
        return await self._replace(
            call,
            f"/transactions/{identity}",
            payload,
            lambda body: _decode_transaction(body, identity),
            status="canceled",
        )


class SetNextBillingDateOperation(_Mutation[models.SetNextBillingDateInput, models.PaddleSubscription]):
    """Change the next Paddle renewal without immediate billing."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.SET_NEXT_BILLING_DATE_DEFINITION, models.PaddleSubscription, "updated"
        )

    async def invoke(
        self, call: Call, input: models.SetNextBillingDateInput
    ) -> MutationAttempt[models.PaddleSubscription]:
        """Validate the requested replacement and send it to Paddle."""
        identity = input.subscription_id
        if not _valid_id(identity, "sub_") or not _future_billing_date(input.next_billed_at):
            return self._invalid()
        payload: dict[str, object] = {
            "next_billed_at": input.next_billed_at,
            "proration_billing_mode": "do_not_bill",
        }
        return await self._replace(
            call,
            f"/subscriptions/{identity}",
            payload,
            lambda body: _subscription(_object(json.loads(body)).get("data"), identity),
            matches=lambda result: result.next_billed_at == input.next_billed_at,
        )
