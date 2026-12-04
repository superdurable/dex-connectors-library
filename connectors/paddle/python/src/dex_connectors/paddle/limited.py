# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Paddle creates guarded by send caps and read-back confirmation."""

from __future__ import annotations

import json
import re
from collections.abc import Awaitable, Callable
from datetime import datetime
from typing import TYPE_CHECKING
from urllib.parse import quote

from dex_connectors.sdk import Call, FailureKind, MutationAttempt, Receipt
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import models
from ._generated import definitions
from .client import _decode_transaction, _Exchange
from .mutations import _definite_refusal, _Input, _Mutation, _Output, _valid_percentage
from .queries import (
    _TAX_CATEGORIES,
    _customer,
    _discount,
    _object,
    _page,
    _page_path,
    _price,
    _product,
    _valid_code,
    _valid_email,
    _valid_id,
)

if TYPE_CHECKING:
    from .client import Client


class _LimitedMutation(_Mutation[_Input, _Output]):
    async def _create(
        self,
        call: Call,
        path: str,
        payload: dict[str, object],
        decode: Callable[[bytes, str], _Output],
        confirms_creation: Callable[[_Output], bool],
        *,
        confirms_readback: Callable[[_Output], bool] | None = None,
        search: Callable[[bool, bool], Awaitable[MutationAttempt[_Output] | None]] | None = None,
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._terminal("defect", FailureKind.LOCAL_DEFECT, "Paddle dispatch fence is unavailable")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, "Paddle dispatch checkpoint is unreadable")
        prior = decision.prior_send_upper_bound
        at_cap = decision.kind == DecisionKind.READ_BACK_REQUIRED or prior >= call.max_sends
        can_resend = prior + 1 < call.max_sends
        provider_id = decision.marker.provider_id if decision.marker else ""
        if search is not None:
            if decision.kind != DecisionKind.SEND_ALLOWED:
                recovered = await search(at_cap, can_resend)
                if recovered is not None:
                    return recovered
        elif provider_id:
            return await self._read_back(call, path, provider_id, can_resend, decode, confirms_readback)
        if at_cap:
            return self._unknown(False, FailureKind.TRANSPORT)
        retry_after_send = search is not None or can_resend

        async def send(_: datetime) -> _Exchange:
            return await self._client._request(call, "POST", path, payload)

        try:
            exchange = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._retry(FailureKind.TRANSPORT, "Paddle dispatch did not complete")
        if exchange.error == "credential":
            if prior:
                return self._retry(
                    FailureKind.AUTHENTICATION, "Paddle credentials are unavailable for resend"
                )
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Paddle no-send checkpoint failed")
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Paddle credentials are invalid")
        if exchange.status in (429, 503):
            return await self._record_resend(fence, exchange.retry_after)
        if _retryable(exchange):
            return self._unknown(retry_after_send, FailureKind.AVAILABILITY, exchange.retry_after)
        if exchange.status != 201:
            if not _definite_refusal(exchange):
                return self._unknown(retry_after_send, FailureKind.TRANSPORT, exchange.retry_after)
            if prior:
                return self._unknown(retry_after_send, FailureKind.TRANSPORT)
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Paddle refusal checkpoint failed")
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Paddle rejected creation"
            )
        try:
            if exchange.error or _contradicts_success(exchange.body):
                raise ValueError("Paddle returned contradictory creation data")
            value = decode(exchange.body, "")
            if not confirms_creation(value):
                raise ValueError("Paddle returned a different resource")
        except (TypeError, ValueError):
            return self._unknown(retry_after_send, FailureKind.PROTOCOL)
        try:
            await fence.record_provider_id(value.id)
        except (CheckpointError, DispatchNotAllowedError):
            pass  # The provider already confirmed the created ID.
        return self._created(value)

    async def _record_resend(self, fence: Fence, delay: float) -> MutationAttempt[_Output]:
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return self._retry(FailureKind.AVAILABILITY, "Paddle resend checkpoint failed")
        return self._retry(FailureKind.AVAILABILITY, "Paddle requested a retry", delay)

    async def _read_back(
        self,
        call: Call,
        path: str,
        identity: str,
        can_resend: bool,
        decode: Callable[[bytes, str], _Output],
        confirms: Callable[[_Output], bool] | None,
    ) -> MutationAttempt[_Output]:
        response = await self._client._get_path(call, f"{path}/{quote(identity, safe='')}")
        if _retryable(response):
            return self._retry(
                FailureKind.AVAILABILITY, "Paddle read-back is unavailable", response.retry_after
            )
        if response.status == 200 and not response.error:
            try:
                value = decode(response.body, identity)
                if confirms is None or confirms(value):
                    return self._created(value)
            except (TypeError, ValueError):
                pass  # A response without matching resource data cannot confirm the write.
        return self._unknown(can_resend, FailureKind.PROTOCOL)

    def _created(self, value: _Output) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(self._branch, value, Receipt(provider_object_id=value.id))

    def _unknown(self, retry: bool, kind: FailureKind, delay: float = 0) -> MutationAttempt[_Output]:
        message = "Paddle creation outcome is unknown"
        if retry:
            return self._retry(kind, message, delay)
        return MutationAttempt.uncertain(self._empty(), self._failure(kind, message), Receipt())


def _retryable(exchange: _Exchange) -> bool:
    return exchange.error == "request" or exchange.status in (408, 429) or exchange.status >= 500


def _contradicts_success(body: bytes) -> bool:
    return any(
        key.lower() == "error" and value is not None for key, value in _object(json.loads(body)).items()
    )


def _matches_call_id(item: object, call: Call) -> bool:
    custom = _object(item).get("custom_data")
    return (
        isinstance(custom, dict)
        and all(value is None or isinstance(value, str) for value in custom.values())
        and custom.get("dex_connector_call_id") == call.id
    )


class CreateCustomerOperation(_LimitedMutation[models.CreateCustomerInput, models.PaddleCustomer]):
    """Create a Paddle customer."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_CUSTOMER_DEFINITION, models.PaddleCustomer, "created")

    async def invoke(
        self, call: Call, input: models.CreateCustomerInput
    ) -> MutationAttempt[models.PaddleCustomer]:
        """Validate input and dispatch a bounded create."""
        if not _valid_email(input.email) or len(input.name.encode()) > 1024:
            return self._invalid()
        payload: dict[str, object] = {
            "email": input.email,
            "name": input.name,
            "custom_data": {"dex_connector_call_id": call.id},
        }
        return await self._create(
            call,
            "/customers",
            payload,
            lambda body, identity: _customer(_object(json.loads(body)).get("data"), identity),
            lambda value: value.email == input.email,
            search=lambda at_cap, can_resend: self._search(call, input, at_cap),
        )

    async def _search(
        self, call: Call, input: models.CreateCustomerInput, at_cap: bool
    ) -> MutationAttempt[models.PaddleCustomer] | None:
        cursor = ""
        seen_cursors: set[str] = set()
        while True:
            path = _page_path("/customers", "ctm_", 1, cursor, filters={"email": input.email})
            response = await self._client._get_path(call, path)
            if response.status != 200 or response.error:
                if _retryable(response):
                    if at_cap:
                        return self._unknown(False, FailureKind.TRANSPORT)
                    return self._retry(
                        FailureKind.AVAILABILITY,
                        "Paddle customer read-back is unavailable",
                        response.retry_after,
                    )
                break
            try:
                rows, has_more, next_cursor = _page(json.loads(response.body), "/customers", "ctm_")
                customers = [_customer(row) for row in rows]
            except (TypeError, ValueError):
                return (
                    self._unknown(False, FailureKind.TRANSPORT)
                    if at_cap
                    else self._unknown(True, FailureKind.PROTOCOL)
                )
            if (
                len(customers) == 1
                and customers[0].email == input.email
                and customers[0].name == input.name
                and _matches_call_id(rows[0], call)
            ):
                return self._created(customers[0])
            if not has_more or next_cursor in seen_cursors:
                break
            seen_cursors.add(next_cursor)
            cursor = next_cursor
        return self._unknown(False, FailureKind.TRANSPORT) if at_cap else None


class CreateDiscountOperation(_LimitedMutation[models.CreateDiscountInput, models.PaddleDiscount]):
    """Create a Paddle discount."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_DISCOUNT_DEFINITION, models.PaddleDiscount, "created")

    async def invoke(
        self, call: Call, input: models.CreateDiscountInput
    ) -> MutationAttempt[models.PaddleDiscount]:
        """Validate input and dispatch a bounded create."""
        if (
            not _valid_code(input.code)
            or not input.description.strip()
            or len(input.description.encode()) > 500
            or not _valid_percentage(input.amount)
        ):
            return self._invalid()
        payload: dict[str, object] = {
            "code": input.code,
            "description": input.description,
            "type": "percentage",
            "amount": input.amount,
            "custom_data": {"dex_connector_call_id": call.id},
        }
        return await self._create(
            call,
            "/discounts",
            payload,
            lambda body, identity: _discount(_object(json.loads(body)).get("data"), identity),
            lambda value: value.code.casefold() == input.code.casefold(),
            search=lambda at_cap, can_resend: self._search(call, input, at_cap, can_resend),
        )

    async def _search(
        self, call: Call, input: models.CreateDiscountInput, at_cap: bool, can_resend: bool
    ) -> MutationAttempt[models.PaddleDiscount] | None:
        path = _page_path("/discounts", "dsc_", 1, "", filters={"code": input.code})
        response = await self._client._get_path(call, path)
        if _retryable(response):
            return self._retry(
                FailureKind.AVAILABILITY, "Paddle discount read-back is unavailable", response.retry_after
            )
        if response.status != 200 or response.error:
            return self._unknown(can_resend, FailureKind.TRANSPORT)
        try:
            rows, _, _ = _page(json.loads(response.body), "/discounts", "dsc_")
            discounts = [_discount(row) for row in rows]
        except (TypeError, ValueError):
            return self._unknown(can_resend, FailureKind.PROTOCOL)
        if len(discounts) == 1:
            candidate = discounts[0]
            if (
                candidate.code.casefold() == input.code.casefold()
                and candidate.description == input.description
                and candidate.amount == input.amount
                and _matches_call_id(rows[0], call)
            ):
                return self._created(candidate)
        if discounts:
            return self._unknown(can_resend, FailureKind.PROTOCOL)
        return self._unknown(can_resend, FailureKind.TRANSPORT) if at_cap else None


class CreateProductOperation(_LimitedMutation[models.CreateProductInput, models.PaddleProduct]):
    """Create a Paddle product."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_PRODUCT_DEFINITION, models.PaddleProduct, "created")

    async def invoke(
        self, call: Call, input: models.CreateProductInput
    ) -> MutationAttempt[models.PaddleProduct]:
        """Validate input and dispatch a bounded create."""
        if (
            not input.name.strip()
            or len(input.name.encode()) > 200
            or input.tax_category not in _TAX_CATEGORIES
            or len(input.description.encode()) > 2048
        ):
            return self._invalid()
        payload: dict[str, object] = {"name": input.name, "tax_category": input.tax_category}
        if input.description:
            payload["description"] = input.description

        def confirms(value: models.PaddleProduct) -> bool:
            return value.name == input.name and value.tax_category == input.tax_category

        return await self._create(
            call,
            "/products",
            payload,
            lambda body, identity: _product(_object(json.loads(body)).get("data"), identity),
            confirms,
            confirms_readback=confirms,
        )


class CreatePriceOperation(_LimitedMutation[models.CreatePriceInput, models.PaddlePrice]):
    """Create a Paddle price."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_PRICE_DEFINITION, models.PaddlePrice, "created")

    async def invoke(self, call: Call, input: models.CreatePriceInput) -> MutationAttempt[models.PaddlePrice]:
        """Validate input and dispatch a bounded create."""
        if (
            not _valid_id(input.product_id, "pro_")
            or not 2 <= len(input.description.encode()) <= 500
            or not input.description.strip()
            or not re.fullmatch(r"[1-9][0-9]{0,15}", input.amount)
            or not re.fullmatch(r"[A-Z]{3}", input.currency_code)
        ):
            return self._invalid()
        payload: dict[str, object] = {
            "product_id": input.product_id,
            "description": input.description,
            "unit_price": {"amount": input.amount, "currency_code": input.currency_code},
        }
        if input.billing_cycle is not None:
            cycle = input.billing_cycle
            if (
                cycle.interval not in ("day", "week", "month", "year")
                or type(cycle.frequency) is not int
                or not 1 <= cycle.frequency <= 2**63 - 1
            ):
                return self._invalid()
            payload["billing_cycle"] = {"interval": cycle.interval, "frequency": cycle.frequency}

        def confirms(value: models.PaddlePrice) -> bool:
            return value.product_id == input.product_id and value.amount == input.amount

        return await self._create(
            call,
            "/prices",
            payload,
            lambda body, identity: _price(_object(json.loads(body)).get("data"), identity),
            confirms,
            confirms_readback=confirms,
        )


class CreateTransactionOperation(_LimitedMutation[models.CreateTransactionInput, models.TransactionStatus]):
    """Create a draft Paddle transaction."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.CREATE_TRANSACTION_DEFINITION, models.TransactionStatus, "created"
        )

    async def invoke(
        self, call: Call, input: models.CreateTransactionInput
    ) -> MutationAttempt[models.TransactionStatus]:
        """Validate input and dispatch a bounded create."""
        if (
            not _valid_id(input.price_id, "pri_")
            or type(input.quantity) is not int
            or not 1 <= input.quantity <= 100000
        ):
            return self._invalid()
        payload: dict[str, object] = {"items": [{"price_id": input.price_id, "quantity": input.quantity}]}
        return await self._create(
            call,
            "/transactions",
            payload,
            _decode_transaction,
            lambda value: value.status in ("draft", "ready"),
        )
