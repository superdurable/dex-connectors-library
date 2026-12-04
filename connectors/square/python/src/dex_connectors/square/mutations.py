# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Square writes using stable Dex call identities and provider confirmations."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Awaitable, Callable
from datetime import date
from hashlib import sha256
from typing import Any, Generic, TypeVar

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

from ._generated import definitions, models
from .client import (
    _REFUSAL_STATUSES,
    Client,
    _decode_payment_envelope,
    _object,
    _reject_json_constant,
    is_valid_path_segment,
)
from .queries import _customer, _identified, _inventory_counts, _order, _path, _refund, _typed_resource

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


class _UnconfirmedWriteResponse(ValueError):
    """A well-formed success response that describes another write."""


class _SquareMutation(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: MutationDefinition,
        empty: Callable[[], _Output],
    ) -> None:
        branches = definition.branches
        if not branches:
            raise ValueError("Square Mutation requires a generated success branch")
        self._client = client
        self._definition = definition
        self._empty = empty
        self._success = branches[0].id
        self._has_not_found = any(branch.id == "notFound" for branch in branches)

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Derive the same provider-compatible key as Go."""
        return IdempotencyKey("dex-" + sha256(call_id.encode()).hexdigest()[:40])

    async def _send(
        self,
        call: Call,
        method: str,
        path: str,
        decode: Callable[[bytes, int], _Output],
        *,
        payload: dict[str, object] | None = None,
        auth_failures: bool = False,
        honor_server_delay: bool = True,
        response_errors_are_protocol: bool = False,
        confirm: Callable[[], Awaitable[_Output | None]] | None = None,
        refuse: Callable[[str, FailureKind], Awaitable[MutationAttempt[_Output]]] | None = None,
        has_possible_earlier_send: bool = False,
        confirm_unmatched: Callable[[], Awaitable[_Output | None]] | None = None,
    ) -> MutationAttempt[_Output]:
        response = await self._client._write_exchange(call, method, path, payload)
        if response.error == "credential":
            if has_possible_earlier_send:
                return self._retry(
                    FailureKind.AUTHENTICATION,
                    "credentials are unavailable after an earlier attempt may have applied the write",
                )
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Square credentials are unavailable")
        if response.error == "construction":
            return self._invalid("Square request could not be encoded")
        status = response.status
        if status == 429:
            return self._retry(FailureKind.RATE_LIMIT, "Square rate limited the write", response.retry_after)
        if status == 503:
            return self._retry(FailureKind.AVAILABILITY, "Square is unavailable", response.retry_after)
        if status in (0, 408) or status >= 500:
            return await self._unavailable(confirm, response.retry_after if honor_server_delay else 0)
        if not 200 <= status < 300:
            if response.error or not _is_definite_refusal(status, response.body):
                return self._retry(FailureKind.AVAILABILITY, "Square write outcome is unknown")
            if status == 404 and self._has_not_found:
                if refuse is not None:
                    return await refuse("notFound", FailureKind.NOT_FOUND)
                return self._terminal("notFound", FailureKind.NOT_FOUND, "Square resource was not found")
            kind = FailureKind.PROVIDER_REJECTION
            if auth_failures and status == 401:
                kind = FailureKind.AUTHENTICATION
            elif auth_failures and status == 403:
                kind = FailureKind.AUTHORIZATION
            if refuse is not None:
                return await refuse("providerRejected", kind)
            return self._terminal("providerRejected", kind, "Square rejected the write")
        if response.error and response_errors_are_protocol:
            return self._retry(FailureKind.PROTOCOL, "Square response could not confirm the write")
        if response.error == "oversize":
            return self._retry(
                FailureKind.RESPONSE_TOO_LARGE, "Square response exceeded its configured limit"
            )
        if response.error:
            return await self._unavailable(confirm)
        try:
            value = decode(response.body, status)
        except _UnconfirmedWriteResponse:
            if confirm_unmatched is not None:
                confirmed_value = await confirm_unmatched()
                if confirmed_value is not None:
                    return MutationAttempt.branch_result(self._success, confirmed_value, Receipt())
            return self._retry(FailureKind.PROTOCOL, "Square response could not confirm the write")
        except (ValueError, TypeError, OverflowError):
            return self._retry(FailureKind.PROTOCOL, "Square response could not confirm the write")
        return MutationAttempt.branch_result(self._success, value, Receipt())

    async def _unavailable(
        self, confirm: Callable[[], Awaitable[_Output | None]] | None, delay: float = 0
    ) -> MutationAttempt[_Output]:
        if confirm is not None:
            value = await confirm()
            if value is not None:
                return MutationAttempt.branch_result(self._success, value, Receipt())
        return self._retry(FailureKind.AVAILABILITY, "Square write outcome is unavailable", delay)

    def _invalid(self, message: str) -> MutationAttempt[_Output]:
        return self._terminal("defect", FailureKind.VALIDATION, message)

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "square", self._definition.operation.operation_id, message)


class _PaymentMutation(_SquareMutation[_Input, models.Payment]):
    async def _send_payment(
        self,
        call: Call,
        method: str,
        path: str,
        *,
        payload: dict[str, object] | None = None,
        payment_id: str = "",
    ) -> MutationAttempt[models.Payment]:
        def decode(body: bytes, _status: int) -> models.Payment:
            payment = _decode_payment_envelope(json.loads(body, parse_constant=_reject_json_constant))
            if payment_id and payment.id != payment_id:
                raise ValueError("Square returned a different payment")
            return payment

        return await self._send(
            call, method, path, decode, payload=payload, auth_failures=True, honor_server_delay=False
        )


class _PaymentTransition:
    """One capture or void that confirms its target status by reading the payment."""

    def __init__(
        self, mutation: _PaymentMutation[Any], call: Call, payment_id: str, target_status: str
    ) -> None:
        self._mutation = mutation
        self._call = call
        self._payment_id = payment_id
        self._target_status = target_status

    async def send(self, path: str, payload: dict[str, object] | None) -> MutationAttempt[models.Payment]:
        """Send the transition; refusals after a possible earlier send never select a branch."""
        return await self._mutation._send(
            self._call,
            "POST",
            path,
            self._decode_response,
            payload=payload,
            auth_failures=True,
            honor_server_delay=False,
            confirm=self.read_confirmed_payment,
            refuse=self.refuse,
            has_possible_earlier_send=_has_possible_earlier_send(self._call),
        )

    async def refuse(self, branch: str, kind: FailureKind) -> MutationAttempt[models.Payment]:
        """Select a definite refusal only when it cannot hide an earlier capture or void."""
        if _has_possible_earlier_send(self._call):
            return await self._mutation._unavailable(self.read_confirmed_payment)
        return self._mutation._terminal(branch, kind, "Square rejected the write")

    async def read_confirmed_payment(self) -> models.Payment | None:
        """Return the payment when Square reports it in the target status."""
        response = await self._mutation._client._write_exchange(
            self._call, "GET", "/payments/" + _path(self._payment_id), None
        )
        if response.error or response.status != 200:
            return None
        try:
            payment = _confirmation_payment(response.body)
        except (ValueError, TypeError, OverflowError):
            return None
        return payment if self._confirms(payment) else None

    def _decode_response(self, body: bytes, _status: int) -> models.Payment:
        payment = _confirmation_payment(body)
        if not self._confirms(payment):
            raise ValueError("Square returned a different payment or payment status")
        return payment

    def _confirms(self, payment: models.Payment) -> bool:
        return payment.id == self._payment_id and payment.status == self._target_status


def _has_possible_earlier_send(call: Call) -> bool:
    """Return whether an earlier attempt may have sent the write; async durability rules out the Fence."""
    context = call.context
    return context is not None and context.attempt > 1


_SQUARE_PAYMENT_STATUSES = frozenset({"APPROVED", "PENDING", "COMPLETED", "CANCELED", "FAILED"})


def _has_response_errors(envelope: dict[str, Any]) -> bool:
    errors = envelope.get("errors")
    return errors is not None and errors != []


def _confirmation_payment(body: bytes) -> models.Payment:
    envelope = _object(json.loads(body, parse_constant=_reject_json_constant))
    if _has_response_errors(envelope):
        raise ValueError("Square reported errors beside the payment")
    payment = _decode_payment_envelope(envelope)
    if payment.status not in _SQUARE_PAYMENT_STATUSES:
        raise ValueError("Square returned an undocumented payment status")
    return payment


def _confirmation_order(body: bytes) -> models.Order:
    envelope = _object(json.loads(body, parse_constant=_reject_json_constant))
    if _has_response_errors(envelope):
        raise ValueError("Square reported errors beside the order")
    return _typed_resource(envelope, "order", _order)


def _is_definite_refusal(status: int, body: bytes) -> bool:
    if status not in _REFUSAL_STATUSES:
        return False
    try:
        envelope = json.loads(body, parse_constant=_reject_json_constant)
    except ValueError:
        return False
    if not isinstance(envelope, dict) or set(envelope) != {"errors"}:
        return False
    entries = envelope["errors"]
    if not isinstance(entries, list) or not entries:
        return False
    for entry in entries:
        if entry is None:
            continue
        if not isinstance(entry, dict):
            return False
        if any(
            entry.get(key) is not None and not isinstance(entry[key], str) for key in ("category", "code")
        ):
            return False
    first = entries[0]
    return isinstance(first, dict) and bool(first.get("category")) and bool(first.get("code"))


def _positive_money(amount: models.Money) -> bool:
    return type(amount.amount) is int and 0 < amount.amount < 2**63 and bool(amount.currency)


def _money_fields(amount: models.Money) -> dict[str, object]:
    return {"amount": amount.amount, "currency": amount.currency}


class CreatePaymentOperation(_PaymentMutation[models.CreatePaymentInput]):
    """Record a cash or external Square payment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_PAYMENT_DEFINITION, models.Payment)

    async def invoke(self, call: Call, input: models.CreatePaymentInput) -> MutationAttempt[models.Payment]:
        """Send a cash or external payment with the stable call key."""
        if input.source_id not in ("CASH", "EXTERNAL") or not _positive_money(input.amount_money):
            return self._invalid("a cash or external source and positive payment amount are required")
        return await self._send_payment(
            call,
            "POST",
            "/payments",
            payload={
                "source_id": input.source_id,
                "amount_money": _money_fields(input.amount_money),
                "idempotency_key": call.idempotency_key,
            },
        )


class UpdatePaymentOperation(_PaymentMutation[models.UpdatePaymentInput]):
    """Replace the amount of an approved Square payment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_PAYMENT_DEFINITION, models.Payment)

    async def invoke(self, call: Call, input: models.UpdatePaymentInput) -> MutationAttempt[models.Payment]:
        """Send an absolute amount replacement with the stable call key."""
        if not is_valid_path_segment(input.payment_id) or not _positive_money(input.amount_money):
            return self._invalid("a payment ID and positive payment amount are required")
        return await self._send_payment(
            call,
            "PUT",
            "/payments/" + _path(input.payment_id),
            payload={
                "payment": {"amount_money": _money_fields(input.amount_money)},
                "idempotency_key": call.idempotency_key,
            },
            payment_id=input.payment_id,
        )


class CancelPaymentOperation(_PaymentMutation[models.CancelPaymentInput]):
    """Void an approved Square payment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CANCEL_PAYMENT_DEFINITION, models.Payment)

    async def invoke(self, call: Call, input: models.CancelPaymentInput) -> MutationAttempt[models.Payment]:
        """Void one payment and confirm a lost response by reading its status."""
        if not is_valid_path_segment(input.payment_id):
            return self._invalid("a Square payment ID is required")
        transition = _PaymentTransition(self, call, input.payment_id, "CANCELED")
        return await transition.send("/payments/" + _path(input.payment_id) + "/cancel", None)


class CompletePaymentOperation(_PaymentMutation[models.CompletePaymentInput]):
    """Capture an approved Square payment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.COMPLETE_PAYMENT_DEFINITION, models.Payment)

    async def invoke(self, call: Call, input: models.CompletePaymentInput) -> MutationAttempt[models.Payment]:
        """Capture one payment and confirm a lost response by reading its status."""
        if not is_valid_path_segment(input.payment_id):
            return self._invalid("a Square payment ID is required")
        transition = _PaymentTransition(self, call, input.payment_id, "COMPLETED")
        return await transition.send("/payments/" + _path(input.payment_id) + "/complete", {})


class RefundPaymentOperation(_SquareMutation[models.RefundPaymentInput, models.Refund]):
    """Refund part or all of a completed Square payment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.REFUND_PAYMENT_DEFINITION, models.Refund)

    async def invoke(self, call: Call, input: models.RefundPaymentInput) -> MutationAttempt[models.Refund]:
        """Send a refund with the stable call key."""
        if not is_valid_path_segment(input.payment_id) or not _positive_money(input.amount_money):
            return self._invalid("a payment ID and positive refund amount are required")
        return await self._send(
            call,
            "POST",
            "/refunds",
            lambda body, _: _typed_resource(
                json.loads(body, parse_constant=_reject_json_constant), "refund", _refund
            ),
            payload={
                "payment_id": input.payment_id,
                "amount_money": _money_fields(input.amount_money),
                "idempotency_key": call.idempotency_key,
            },
            auth_failures=True,
        )


_DECIMAL_QUANTITY = re.compile(r"[0-9]+(?:\.[0-9]+)?")
_CALENDAR_DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_COUNT_TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})"
    r"(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))"
)


def _calendar_day_is_valid(year: str, month: str, day: str) -> bool:
    try:
        date(int(year) or 400, int(month), int(day))
    except ValueError:
        return False
    return True


def _valid_invoice_date(value: str) -> bool:
    match = _CALENDAR_DATE.fullmatch(value)
    return match is not None and _calendar_day_is_valid(match[1], match[2], match[3])


def _valid_count_timestamp(value: str) -> bool:
    match = _COUNT_TIMESTAMP.fullmatch(value)
    return (
        match is not None
        and _calendar_day_is_valid(match[1], match[2], match[3])
        and int(match[4]) <= 23
        and int(match[5]) <= 59
        and int(match[6]) <= 59
        and int(match[7] or 0) <= 24
        and int(match[8] or 0) <= 60
    )


def _valid_order_quantity(value: str) -> bool:
    if _DECIMAL_QUANTITY.fullmatch(value) is None:
        return False
    quantity = float(value)
    return quantity > 0 and math.isfinite(quantity)


def _valid_invoice_target(invoice_id: str, version: int) -> bool:
    return is_valid_path_segment(invoice_id) and type(version) is int and 0 <= version < 2**31


def _customer_fields(input: models.CreateCustomerInput | models.UpdateCustomerInput) -> dict[str, object]:
    return {
        name: value
        for name, value in (
            ("given_name", input.given_name),
            ("family_name", input.family_name),
            ("email_address", input.email_address),
        )
        if value
    }


def _customer_document(body: bytes, _status: int) -> models.Customer:
    return _typed_resource(json.loads(body, parse_constant=_reject_json_constant), "customer", _customer)


def _order_document(body: bytes, _status: int) -> models.Order:
    return _typed_resource(json.loads(body, parse_constant=_reject_json_constant), "order", _order)


def _invoice_document(body: bytes, _status: int) -> models.Invoice:
    return models.Invoice(_identified(json.loads(body, parse_constant=_reject_json_constant), "invoice"))


def _catalog_document(body: bytes, _status: int) -> models.CatalogObject:
    return models.CatalogObject(_identified(json.loads(body, parse_constant=_reject_json_constant), "object"))


def _inventory_document(body: bytes, _status: int) -> models.InventoryCounts:
    counts = _inventory_counts(json.loads(body, parse_constant=_reject_json_constant))
    if not counts.counts:
        raise ValueError("Square did not return reconciled inventory counts")
    return counts


def _deleted_catalog_objects(body: bytes, _status: int) -> models.DeletedCatalogObjects:
    document = json.loads(body, parse_constant=_reject_json_constant)
    ids = document.get("deleted_object_ids") if isinstance(document, dict) else None
    if (
        not isinstance(ids, list)
        or not ids
        or any(id_value is not None and not isinstance(id_value, str) for id_value in ids)
    ):
        raise ValueError("Square did not return deleted object IDs")
    return models.DeletedCatalogObjects(tuple("" if value is None else value for value in ids))


class CreateCustomerOperation(_SquareMutation[models.CreateCustomerInput, models.Customer]):
    """Create one customer with a stable provider key."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_CUSTOMER_DEFINITION, models.Customer)

    async def invoke(self, call: Call, input: models.CreateCustomerInput) -> MutationAttempt[models.Customer]:
        """Create a customer using the supplied profile fields."""
        fields = _customer_fields(input)
        if not fields:
            return self._invalid("a customer name or email address is required")
        if input.reference_id:
            fields["reference_id"] = input.reference_id
        fields["idempotency_key"] = call.idempotency_key
        return await self._send(call, "POST", "/customers", _customer_document, payload=fields)


class UpdateCustomerOperation(_SquareMutation[models.UpdateCustomerInput, models.Customer]):
    """Replace selected customer profile fields by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_CUSTOMER_DEFINITION, models.Customer)

    async def invoke(self, call: Call, input: models.UpdateCustomerInput) -> MutationAttempt[models.Customer]:
        """Send nonblank replacement fields."""
        fields = _customer_fields(input)
        if not is_valid_path_segment(input.customer_id) or not fields:
            return self._invalid("a customer ID and a replacement field are required")
        return await self._send(
            call, "PUT", "/customers/" + _path(input.customer_id), _customer_document, payload=fields
        )


class DeleteCustomerOperation(_SquareMutation[models.DeleteCustomerInput, models.DeletedCustomer]):
    """Delete one customer by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_CUSTOMER_DEFINITION, models.DeletedCustomer)

    async def invoke(
        self, call: Call, input: models.DeleteCustomerInput
    ) -> MutationAttempt[models.DeletedCustomer]:
        """Delete one customer and require an empty acknowledgement."""
        if not is_valid_path_segment(input.customer_id):
            return self._invalid("a customer ID is required")

        def decode(body: bytes, status: int) -> models.DeletedCustomer:
            if status == 204:
                confirmed = not body
            else:
                confirmed = json.loads(body, parse_constant=_reject_json_constant) in (None, {})
            if not confirmed:
                raise ValueError("Square did not confirm customer deletion")
            return models.DeletedCustomer(input.customer_id)

        return await self._send(
            call,
            "DELETE",
            "/customers/" + _path(input.customer_id),
            decode,
            response_errors_are_protocol=True,
        )


class CreateOrderOperation(_SquareMutation[models.CreateOrderInput, models.Order]):
    """Create an order with one custom-priced line item."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_ORDER_DEFINITION, models.Order)

    async def invoke(self, call: Call, input: models.CreateOrderInput) -> MutationAttempt[models.Order]:
        """Create an order using a location and a positive decimal quantity."""
        money = input.base_price_money
        if (
            not is_valid_path_segment(input.location_id)
            or not input.line_item_name
            or not _valid_order_quantity(input.quantity)
            or type(money.amount) is not int
            or not 0 <= money.amount < 2**63
            or not money.currency
        ):
            return self._invalid("a location, item, positive decimal quantity, and price are required")
        order: dict[str, object] = {
            "location_id": input.location_id,
            "line_items": [
                {
                    "name": input.line_item_name,
                    "quantity": input.quantity,
                    "base_price_money": _money_fields(money),
                }
            ],
        }
        if input.reference_id:
            order["reference_id"] = input.reference_id
        return await self._send(
            call,
            "POST",
            "/orders",
            _order_document,
            payload={"order": order, "idempotency_key": call.idempotency_key},
        )


class UpdateOrderOperation(_SquareMutation[models.UpdateOrderInput, models.Order]):
    """Replace an open order's external reference at its current version."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_ORDER_DEFINITION, models.Order)

    async def invoke(self, call: Call, input: models.UpdateOrderInput) -> MutationAttempt[models.Order]:
        """Confirm the provider returned the requested order and reference."""
        if (
            not is_valid_path_segment(input.order_id)
            or type(input.version) is not int
            or not 0 < input.version < 2**63
            or not input.reference_id
        ):
            return self._invalid("an order ID, positive version, and reference are required")
        confirmation = _OrderUpdateConfirmation(self, call, input)
        payload: dict[str, object] = {
            "order": {"version": input.version, "reference_id": input.reference_id},
            "idempotency_key": call.idempotency_key,
        }
        return await self._send(
            call,
            "PUT",
            "/orders/" + _path(input.order_id),
            confirmation.decode_response,
            payload=payload,
            refuse=confirmation.refuse,
            has_possible_earlier_send=_has_possible_earlier_send(call),
            confirm_unmatched=confirmation.read_confirmed_order,
        )


class _OrderUpdateConfirmation:
    """Confirms an order update by its reference at a version newer than the requested one."""

    def __init__(self, mutation: UpdateOrderOperation, call: Call, input: models.UpdateOrderInput) -> None:
        self._mutation = mutation
        self._client = mutation._client
        self._call = call
        self._input = input

    async def refuse(self, branch: str, kind: FailureKind) -> MutationAttempt[models.Order]:
        """Select a definite refusal only when it cannot hide an earlier order update."""
        if _has_possible_earlier_send(self._call):
            return await self._mutation._unavailable(self.read_confirmed_order)
        return self._mutation._terminal(branch, kind, "Square rejected the write")

    def decode_response(self, body: bytes, _status: int) -> models.Order:
        """Decode the update response, flagging a 200 that may not reflect this update."""
        order = _confirmation_order(body)
        if not self._confirms(order):
            raise _UnconfirmedWriteResponse("Square did not confirm the requested order reference")
        return order

    async def read_confirmed_order(self) -> models.Order | None:
        """Read the order, since a 200 for a reused idempotency key may not reflect this update."""
        response = await self._client._write_exchange(
            self._call, "GET", "/orders/" + _path(self._input.order_id), None
        )
        if response.error or response.status != 200:
            return None
        try:
            order = _confirmation_order(response.body)
        except (ValueError, TypeError, OverflowError):
            return None
        return order if self._confirms(order) else None

    def _confirms(self, order: models.Order) -> bool:
        return (
            order.id == self._input.order_id
            and order.reference_id == self._input.reference_id
            and order.version > self._input.version
        )


class UpsertCatalogObjectOperation(_SquareMutation[models.UpsertCatalogObjectInput, models.CatalogObject]):
    """Replace a Square ITEM while keeping the supplied fields and variations."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.UPSERT_CATALOG_OBJECT_DEFINITION, lambda: models.CatalogObject({})
        )

    async def invoke(
        self, call: Call, input: models.UpsertCatalogObjectInput
    ) -> MutationAttempt[models.CatalogObject]:
        """Send the complete provider object with a stable write key."""
        item = input.object
        if not isinstance(item, dict) or item.get("type") != "ITEM":
            return self._invalid("a complete Square ITEM object is required")
        item_id, data = item.get("id"), item.get("item_data")
        if (
            not isinstance(item_id, str)
            or not item_id
            or not isinstance(data, dict)
            or data.get("name") is None
        ):
            return self._invalid("a complete Square ITEM object is required")
        return await self._send(
            call,
            "POST",
            "/catalog/object",
            _catalog_document,
            payload={"object": item, "idempotency_key": call.idempotency_key},
        )


class DeleteCatalogObjectOperation(
    _SquareMutation[models.DeleteCatalogObjectInput, models.DeletedCatalogObjects]
):
    """Delete an object and return IDs of the deleted objects and their dependents."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_CATALOG_OBJECT_DEFINITION, models.DeletedCatalogObjects)

    async def invoke(
        self, call: Call, input: models.DeleteCatalogObjectInput
    ) -> MutationAttempt[models.DeletedCatalogObjects]:
        """Delete the selected catalog object."""
        if not is_valid_path_segment(input.object_id):
            return self._invalid("a catalog object ID is required")
        return await self._send(
            call, "DELETE", "/catalog/object/" + _path(input.object_id), _deleted_catalog_objects
        )


class CreateInvoiceOperation(_SquareMutation[models.CreateInvoiceInput, models.Invoice]):
    """Create a draft invoice for the outstanding balance of a Square order."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_INVOICE_DEFINITION, lambda: models.Invoice({}))

    async def invoke(self, call: Call, input: models.CreateInvoiceInput) -> MutationAttempt[models.Invoice]:
        """Create an email-delivered balance invoice for the supplied customer."""
        if not all(
            is_valid_path_segment(value) for value in (input.order_id, input.location_id, input.customer_id)
        ):
            return self._invalid("valid order, location, and customer IDs are required")
        if not _valid_invoice_date(input.due_date):
            return self._invalid("a calendar due date in YYYY-MM-DD format is required")
        invoice = {
            "order_id": input.order_id,
            "location_id": input.location_id,
            "primary_recipient": {"customer_id": input.customer_id},
            "payment_requests": [{"request_type": "BALANCE", "due_date": input.due_date}],
            "delivery_method": "EMAIL",
            "accepted_payment_methods": {"card": True},
        }
        return await self._send(
            call,
            "POST",
            "/invoices",
            _invoice_document,
            payload={"invoice": invoice, "idempotency_key": call.idempotency_key},
        )


class UpdateInvoiceOperation(_SquareMutation[models.UpdateInvoiceInput, models.Invoice]):
    """Replace an invoice description at the supplied version."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_INVOICE_DEFINITION, lambda: models.Invoice({}))

    async def invoke(self, call: Call, input: models.UpdateInvoiceInput) -> MutationAttempt[models.Invoice]:
        """Send the replacement description, including a blank value."""
        if not _valid_invoice_target(input.invoice_id, input.version):
            return self._invalid("an invoice ID and nonnegative version are required")
        return await self._send(
            call,
            "PUT",
            "/invoices/" + _path(input.invoice_id),
            _invoice_document,
            payload={
                "invoice": {"description": input.description, "version": input.version},
                "idempotency_key": call.idempotency_key,
            },
        )


class PublishInvoiceOperation(_SquareMutation[models.PublishInvoiceInput, models.Invoice]):
    """Publish a draft invoice at the supplied version."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.PUBLISH_INVOICE_DEFINITION, lambda: models.Invoice({}))

    async def invoke(self, call: Call, input: models.PublishInvoiceInput) -> MutationAttempt[models.Invoice]:
        """Publish with the stable provider key."""
        if not _valid_invoice_target(input.invoice_id, input.version):
            return self._invalid("an invoice ID and nonnegative version are required")
        return await self._send(
            call,
            "POST",
            "/invoices/" + _path(input.invoice_id) + "/publish",
            _invoice_document,
            payload={"version": input.version, "idempotency_key": call.idempotency_key},
        )


class CancelInvoiceOperation(_SquareMutation[models.CancelInvoiceInput, models.Invoice]):
    """Cancel a published invoice at the supplied version."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CANCEL_INVOICE_DEFINITION, lambda: models.Invoice({}))

    async def invoke(self, call: Call, input: models.CancelInvoiceInput) -> MutationAttempt[models.Invoice]:
        """Cancel the selected version of the invoice."""
        if not _valid_invoice_target(input.invoice_id, input.version):
            return self._invalid("an invoice ID and nonnegative version are required")
        return await self._send(
            call,
            "POST",
            "/invoices/" + _path(input.invoice_id) + "/cancel",
            _invoice_document,
            payload={"version": input.version},
        )


class DeleteInvoiceOperation(_SquareMutation[models.DeleteInvoiceInput, models.DeletedInvoice]):
    """Delete a draft invoice at the supplied version."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_INVOICE_DEFINITION, models.DeletedInvoice)

    async def invoke(
        self, call: Call, input: models.DeleteInvoiceInput
    ) -> MutationAttempt[models.DeletedInvoice]:
        """Delete the selected version and require an empty JSON object."""
        if not _valid_invoice_target(input.invoice_id, input.version):
            return self._invalid("an invoice ID and nonnegative version are required")

        def decode(body: bytes, _status: int) -> models.DeletedInvoice:
            if json.loads(body, parse_constant=_reject_json_constant) != {}:
                raise ValueError("Square did not confirm invoice deletion")
            return models.DeletedInvoice(input.invoice_id)

        return await self._send(
            call, "DELETE", f"/invoices/{_path(input.invoice_id)}?version={input.version}", decode
        )


class SetInventoryPhysicalCountOperation(
    _SquareMutation[models.SetInventoryPhysicalCountInput, models.InventoryCounts]
):
    """Reconcile one physical inventory count at a fixed observation time."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.SET_INVENTORY_PHYSICAL_COUNT_DEFINITION, models.InventoryCounts)

    def idempotency_key(
        self, call_id: CallID, input: models.SetInventoryPhysicalCountInput
    ) -> IdempotencyKey:
        """Use the unmodified Dex call ID as the Square inventory idempotency key."""
        return IdempotencyKey(call_id)

    async def invoke(
        self, call: Call, input: models.SetInventoryPhysicalCountInput
    ) -> MutationAttempt[models.InventoryCounts]:
        """Reconcile the supplied count without changing the observation time on retry."""
        if (
            not is_valid_path_segment(input.catalog_object_id)
            or not is_valid_path_segment(input.location_id)
            or _DECIMAL_QUANTITY.fullmatch(input.quantity) is None
            or not _valid_count_timestamp(input.occurred_at)
        ):
            return self._invalid("valid IDs, a nonnegative decimal quantity, and RFC3339 time are required")
        count = {
            "catalog_object_id": input.catalog_object_id,
            "location_id": input.location_id,
            "state": "IN_STOCK",
            "quantity": input.quantity,
            "occurred_at": input.occurred_at,
        }
        return await self._send(
            call,
            "POST",
            "/inventory/changes/batch-create",
            _inventory_document,
            payload={
                "idempotency_key": call.idempotency_key,
                "changes": [{"type": "PHYSICAL_COUNT", "physical_count": count}],
            },
        )
