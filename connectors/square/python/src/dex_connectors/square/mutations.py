# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Square writes using stable Dex call identities and provider confirmations."""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable
from hashlib import sha256
from typing import Generic, TypeVar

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
    _reject_json_constant,
    is_valid_path_segment,
)
from .queries import _path, _refund, _typed_resource

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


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
        decode: Callable[[bytes], _Output],
        *,
        payload: dict[str, object] | None = None,
        auth_failures: bool = False,
        honor_server_delay: bool = True,
        confirm: Callable[[], Awaitable[_Output | None]] | None = None,
    ) -> MutationAttempt[_Output]:
        response = await self._client._write_exchange(call, method, path, payload)
        if response.error == "credential":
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
                return self._terminal("notFound", FailureKind.NOT_FOUND, "Square resource was not found")
            kind = FailureKind.PROVIDER_REJECTION
            if auth_failures and status == 401:
                kind = FailureKind.AUTHENTICATION
            elif auth_failures and status == 403:
                kind = FailureKind.AUTHORIZATION
            return self._terminal("providerRejected", kind, "Square rejected the write")
        if response.error == "oversize":
            return self._retry(
                FailureKind.RESPONSE_TOO_LARGE, "Square response exceeded its configured limit"
            )
        if response.error:
            return await self._unavailable(confirm)
        try:
            value = decode(response.body)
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
        confirmation_status: str = "",
    ) -> MutationAttempt[models.Payment]:
        def matches(payment: models.Payment) -> bool:
            return (not payment_id or payment.id == payment_id) and (
                not confirmation_status or payment.status == confirmation_status
            )

        def decode(body: bytes) -> models.Payment:
            payment = _decode_payment_envelope(json.loads(body, parse_constant=_reject_json_constant))
            if not matches(payment):
                raise ValueError("Square returned a different payment or payment status")
            return payment

        async def confirm() -> models.Payment | None:
            outcome = await self._client.get_payment().invoke(call, models.GetPaymentInput(payment_id))
            payment = outcome.value
            return payment if outcome.branch == "found" and payment is not None and matches(payment) else None

        return await self._send(
            call,
            method,
            path,
            decode,
            payload=payload,
            auth_failures=True,
            honor_server_delay=False,
            confirm=confirm if confirmation_status else None,
        )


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
        return await self._send_payment(
            call,
            "POST",
            "/payments/" + _path(input.payment_id) + "/cancel",
            payment_id=input.payment_id,
            confirmation_status="CANCELED",
        )


class CompletePaymentOperation(_PaymentMutation[models.CompletePaymentInput]):
    """Capture an approved Square payment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.COMPLETE_PAYMENT_DEFINITION, models.Payment)

    async def invoke(self, call: Call, input: models.CompletePaymentInput) -> MutationAttempt[models.Payment]:
        """Capture one payment and confirm a lost response by reading its status."""
        if not is_valid_path_segment(input.payment_id):
            return self._invalid("a Square payment ID is required")
        return await self._send_payment(
            call,
            "POST",
            "/payments/" + _path(input.payment_id) + "/complete",
            payload={},
            payment_id=input.payment_id,
            confirmation_status="COMPLETED",
        )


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
            lambda body: _typed_resource(
                json.loads(body, parse_constant=_reject_json_constant), "refund", _refund
            ),
            payload={
                "payment_id": input.payment_id,
                "amount_money": _money_fields(input.amount_money),
                "idempotency_key": call.idempotency_key,
            },
            auth_failures=True,
        )
