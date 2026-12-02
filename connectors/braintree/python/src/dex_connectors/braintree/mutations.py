# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Braintree writes with provider request correlation and repeat-safe outcomes."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from ipaddress import ip_address
from typing import Any, ClassVar, Generic, TypeVar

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
from .client import Client, _Exchange, _valid_graphql_id
from .queries import _array_or_empty, _object, _string, _valid_byte_length, _valid_order_id

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


class _Mutation(Generic[_Input, _Output]):
    _definition: ClassVar[MutationDefinition]
    _query: ClassVar[str]
    _empty: Callable[[], _Output]
    _success: ClassVar[str]
    _financial: ClassVar[bool] = False
    _has_not_found_branch: ClassVar[bool] = True

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Return the stable call ID for provider correlation."""
        return IdempotencyKey(call_id)

    async def _write(
        self,
        call: Call,
        values: dict[str, Any],
        decode: Callable[[Any], _Output],
    ) -> MutationAttempt[_Output]:
        request = {"clientMutationId": call.id, **values}
        if self._financial:
            request["apiRequestKey"] = call.idempotency_key
        response = await self._client._graphql(call, self._query, {"input": request})
        has_prior = call.context is not None and call.context.attempt > 1
        return self._complete(response, has_prior, decode)

    def _complete(
        self,
        response: _Exchange,
        has_prior: bool,
        decode: Callable[[Any], _Output],
    ) -> MutationAttempt[_Output]:
        failure = self._wire_failure(response, has_prior)
        if failure is not None:
            return failure
        try:
            document = _object(_json(response.body))
            data = document.get("data")
            if self._financial and data is not None:
                for value in _object(data).values():
                    if value is not None:
                        _object(value)
            errors = _array_or_empty(document.get("errors"))
            if errors:
                if self._financial:
                    if data or has_prior:
                        return self._protocol()
                elif data is not None:
                    return self._protocol()
                return self._graphql_failure(errors, has_prior, response.retry_after)
            payload = _object(data).get(self._definition.operation.operation_id)
            if payload is None:
                return self._protocol()
            result = decode(payload)
        except (ValueError, TypeError, RecursionError):
            return self._protocol()
        return MutationAttempt.branch_result(self._success, result, Receipt())

    def _wire_failure(self, response: _Exchange, has_prior: bool) -> MutationAttempt[_Output] | None:
        if response.error == "credential":
            if has_prior:
                return self._retry(FailureKind.TRANSPORT, "an earlier Braintree write remains unconfirmed")
            return self._branch("defect", FailureKind.AUTHENTICATION, "Braintree credentials are unavailable")
        if response.error and response.error != "too_large":
            return self._retry(FailureKind.TRANSPORT, "Braintree write outcome is unknown")
        if response.status == 429:
            return self._retry(
                FailureKind.RATE_LIMIT, "Braintree rate limited the mutation", response.retry_after
            )
        if response.status == 408 or response.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Braintree write outcome is unknown", response.retry_after
            )
        if response.status != 200:
            if has_prior or not _definite_refusal(response):
                return self._retry(
                    FailureKind.TRANSPORT,
                    "Braintree write outcome is unknown",
                    response.retry_after if self._financial else 0,
                )
            return self._branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Braintree rejected HTTP {response.status}",
            )
        if response.error == "too_large":
            return self._retry(
                FailureKind.RESPONSE_TOO_LARGE, "Braintree write response exceeded the configured limit"
            )
        return None

    def _graphql_failure(self, errors: list[Any], has_prior: bool, delay: float) -> MutationAttempt[_Output]:
        outcome = _write_error_outcome(errors)
        if outcome is FailureKind.RATE_LIMIT:
            return self._retry(outcome, "Braintree reported a resource limit", delay)
        if outcome is FailureKind.AVAILABILITY:
            return self._retry(outcome, "Braintree reported a temporary failure", delay)
        if not has_prior and self._has_not_found_branch and outcome is FailureKind.NOT_FOUND:
            return self._branch("notFound", outcome, "Braintree did not find the resource")
        if not has_prior and outcome is FailureKind.PROVIDER_REJECTION:
            return self._branch("providerRejected", outcome, "Braintree rejected the mutation")
        if self._financial:
            return self._protocol()
        return self._retry(FailureKind.TRANSPORT, "Braintree write outcome is unknown")

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "braintree", self._definition.operation.operation_id, message)

    def _branch(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _invalid(self, message: str) -> MutationAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, message)

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _protocol(self) -> MutationAttempt[_Output]:
        return self._retry(FailureKind.PROTOCOL, "Braintree returned invalid mutation confirmation")


class _TransactionMutation(_Mutation[_Input, models.TransactionProfile]):
    _empty = models.TransactionProfile
    _financial = True

    async def _transaction(
        self,
        call: Call,
        values: dict[str, Any],
        expected_id: str = "",
    ) -> MutationAttempt[models.TransactionProfile]:
        return await self._write(
            call,
            values,
            lambda payload: models.TransactionProfile(
                *_financial_profile(payload, "transaction", expected_id),
            ),
        )


class ChargePaymentMethodOperation(_TransactionMutation[models.ChargePaymentMethodInput]):
    """Charge one Braintree payment method with provider deduplication."""

    _definition = definitions.CHARGE_PAYMENT_METHOD_DEFINITION
    _query = (
        "mutation ChargePaymentMethod($input: ChargePaymentMethodInput!) "
        "{ chargePaymentMethod(input: $input) { transaction { id status } } }"
    )
    _success = "charged"

    async def invoke(
        self, call: Call, input: models.ChargePaymentMethodInput
    ) -> MutationAttempt[models.TransactionProfile]:
        """Send an amount and optional merchant routing fields."""
        if not (
            _valid_graphql_id(input.payment_method_id)
            and _valid_amount(input.amount)
            and (not input.merchant_account_id or _valid_graphql_id(input.merchant_account_id))
            and _valid_order_id(input.order_id)
        ):
            return self._invalid("financial mutation input is invalid")
        transaction = {"amount": input.amount}
        if input.merchant_account_id:
            transaction["merchantAccountId"] = input.merchant_account_id
        if input.order_id:
            transaction["orderId"] = input.order_id
        return await self._transaction(
            call, {"paymentMethodId": input.payment_method_id, "transaction": transaction}
        )


class CaptureTransactionOperation(_TransactionMutation[models.CaptureTransactionInput]):
    """Capture an existing authorization with provider deduplication."""

    _definition = definitions.CAPTURE_TRANSACTION_DEFINITION
    _query = (
        "mutation CaptureTransaction($input: CaptureTransactionInput!) "
        "{ captureTransaction(input: $input) { transaction { id status } } }"
    )
    _success = "captured"

    async def invoke(
        self, call: Call, input: models.CaptureTransactionInput
    ) -> MutationAttempt[models.TransactionProfile]:
        """Capture the specified amount or the full authorization."""
        if not _valid_graphql_id(input.transaction_id) or (input.amount and not _valid_amount(input.amount)):
            return self._invalid("financial mutation input is invalid")
        values: dict[str, Any] = {"transactionId": input.transaction_id}
        if input.amount:
            values["transaction"] = {"amount": input.amount}
        return await self._transaction(call, values, input.transaction_id)


class VoidTransactionOperation(_TransactionMutation[models.GetTransactionInput]):
    """Void a selected transaction with provider deduplication."""

    _definition = definitions.VOID_TRANSACTION_DEFINITION
    _query = (
        "mutation VoidTransaction($input: VoidTransactionInput!) "
        "{ voidTransaction(input: $input) { transaction { id status } } }"
    )
    _success = "voided"

    async def invoke(
        self, call: Call, input: models.GetTransactionInput
    ) -> MutationAttempt[models.TransactionProfile]:
        """Void the selected transaction and confirm its identity."""
        if not _valid_graphql_id(input.transaction_id):
            return self._invalid("financial mutation input is invalid")
        return await self._transaction(call, {"transactionId": input.transaction_id}, input.transaction_id)


class RefundTransactionOperation(_Mutation[models.RefundTransactionInput, models.RefundProfile]):
    """Refund a transaction using a stable provider request key."""

    _definition = definitions.REFUND_TRANSACTION_DEFINITION
    _query = (
        "mutation RefundTransaction($input: RefundTransactionInput!) "
        "{ refundTransaction(input: $input) { refund { id status } } }"
    )
    _success = "refunded"
    _empty = models.RefundProfile
    _financial = True

    async def invoke(
        self, call: Call, input: models.RefundTransactionInput
    ) -> MutationAttempt[models.RefundProfile]:
        """Refund the supplied amount or the full eligible transaction."""
        if (
            not _valid_graphql_id(input.transaction_id)
            or (input.amount and not _valid_amount(input.amount))
            or not _valid_order_id(input.order_id)
        ):
            return self._invalid("financial mutation input is invalid")
        values: dict[str, Any] = {"transactionId": input.transaction_id}
        refund = {
            key: value for key, value in (("amount", input.amount), ("orderId", input.order_id)) if value
        }
        if refund:
            values["refund"] = refund
        return await self._write(
            call, values, lambda payload: models.RefundProfile(*_financial_profile(payload, "refund"))
        )


class UpdateCustomerOperation(_Mutation[models.UpdateCustomerInput, models.CustomerProfile]):
    """Replace the selected customer's contact fields."""

    _definition = definitions.UPDATE_CUSTOMER_DEFINITION
    _query = (
        "mutation UpdateCustomer($input: UpdateCustomerInput!) "
        "{ updateCustomer(input: $input) { customer { id firstName lastName email } } }"
    )
    _success = "updated"
    _empty = models.CustomerProfile

    async def invoke(
        self, call: Call, input: models.UpdateCustomerInput
    ) -> MutationAttempt[models.CustomerProfile]:
        """Write absolute contact fields, including explicit blanks."""
        if not (
            _valid_graphql_id(input.customer_id)
            and _valid_order_id(input.first_name)
            and _valid_order_id(input.last_name)
            and _valid_customer_email(input.email)
        ):
            return self._invalid("customer contact fields are invalid")
        return await self._write(
            call,
            {
                "customerId": input.customer_id,
                "customer": {
                    "firstName": input.first_name,
                    "lastName": input.last_name,
                    "email": input.email,
                },
            },
            lambda payload: _customer_profile(payload, input.customer_id),
        )


class DeleteCustomerOperation(_Mutation[models.GetCustomerInput, models.CustomerDeleteResult]):
    """Delete a customer whose payment methods were removed."""

    _definition = definitions.DELETE_CUSTOMER_DEFINITION
    _query = (
        "mutation DeleteCustomer($input: DeleteCustomerInput!) "
        "{ deleteCustomer(input: $input) { clientMutationId } }"
    )
    _success = "deleted"
    _empty = models.CustomerDeleteResult

    async def invoke(
        self, call: Call, input: models.GetCustomerInput
    ) -> MutationAttempt[models.CustomerDeleteResult]:
        """Delete the selected customer and confirm the payload."""
        if not _valid_graphql_id(input.customer_id):
            return self._invalid("customerId is invalid")
        return await self._write(
            call,
            {"customerId": input.customer_id},
            lambda _: models.CustomerDeleteResult(input.customer_id, True),
        )


class DeletePaymentMethodFromVaultOperation(
    _Mutation[models.GetPaymentMethodInput, models.PaymentMethodDeleteResult]
):
    """Remove one payment method from the vault."""

    _definition = definitions.DELETE_PAYMENT_METHOD_FROM_VAULT_DEFINITION
    _query = (
        "mutation DeletePaymentMethodFromVault($input: DeletePaymentMethodFromVaultInput!) "
        "{ deletePaymentMethodFromVault(input: $input) { clientMutationId } }"
    )
    _success = "deleted"
    _empty = models.PaymentMethodDeleteResult

    async def invoke(
        self, call: Call, input: models.GetPaymentMethodInput
    ) -> MutationAttempt[models.PaymentMethodDeleteResult]:
        """Delete the selected payment method and confirm the payload."""
        if not _valid_graphql_id(input.payment_method_id):
            return self._invalid("paymentMethodId is invalid")
        return await self._write(
            call,
            {"paymentMethodId": input.payment_method_id},
            lambda _: models.PaymentMethodDeleteResult(input.payment_method_id, True),
        )


class DeleteDisputeEvidenceOperation(
    _Mutation[models.DeleteDisputeEvidenceInput, models.DisputeEvidenceDeleteResult]
):
    """Remove one Braintree dispute evidence record."""

    _definition = definitions.DELETE_DISPUTE_EVIDENCE_DEFINITION
    _query = (
        "mutation DeleteDisputeEvidence($input: DeleteDisputeEvidenceInput!) "
        "{ deleteDisputeEvidence(input: $input) { clientMutationId } }"
    )
    _success = "deleted"
    _empty = models.DisputeEvidenceDeleteResult

    async def invoke(
        self, call: Call, input: models.DeleteDisputeEvidenceInput
    ) -> MutationAttempt[models.DisputeEvidenceDeleteResult]:
        """Remove the evidence and return its identity."""
        if not _valid_graphql_id(input.dispute_id) or not _valid_graphql_id(input.evidence_id):
            return self._invalid("dispute evidence IDs are invalid")
        return await self._write(
            call,
            {"disputeId": input.dispute_id, "evidenceId": input.evidence_id},
            lambda _: models.DisputeEvidenceDeleteResult(input.dispute_id, input.evidence_id, True),
        )


def _financial_profile(payload: Any, resource: str, expected_id: str = "") -> tuple[str, str]:
    entry = _object(_object(payload).get(resource))
    identity, status = _string(entry, "id"), _string(entry, "status")
    if not _valid_graphql_id(identity) or not status or (expected_id and identity != expected_id):
        raise ValueError("invalid financial result identity")
    return identity, status


def _customer_profile(payload: Any, expected_id: str = "") -> models.CustomerProfile:
    customer = _object(_object(payload).get("customer"))
    identity = _string(customer, "id")
    if not _valid_graphql_id(identity) or (expected_id and identity != expected_id):
        raise ValueError("invalid customer identity")
    return models.CustomerProfile(
        identity, _string(customer, "firstName"), _string(customer, "lastName"), _string(customer, "email")
    )


def _valid_amount(value: str) -> bool:
    return re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{2,3})?", value) is not None and any(
        "1" <= ch <= "9" for ch in value
    )


_EMAIL_WORD = r"[^\x00-\x20\x7f()<>\[\]:;@\\,.\x22]+"
_EMAIL_ATOM = re.compile(rf"{_EMAIL_WORD}(?:\.{_EMAIL_WORD})*")


def _valid_customer_email(value: str) -> bool:
    if value == "":
        return True
    if not _valid_byte_length(value, 254) or value.strip() != value:
        return False
    local, _, domain = value.partition("@")
    if not _EMAIL_ATOM.fullmatch(local):
        return False
    if _EMAIL_ATOM.fullmatch(domain):
        return True
    if not (domain.startswith("[") and domain.endswith("]")) or "%" in domain:
        return False
    try:
        ip_address(domain[1:-1])
    except ValueError:
        return False
    return True


_ERROR_CLASSES = {
    "NOT_FOUND": FailureKind.NOT_FOUND,
    "VALIDATION": FailureKind.PROVIDER_REJECTION,
    "AUTHORIZATION": FailureKind.PROVIDER_REJECTION,
    "RESOURCE_LIMIT": FailureKind.RATE_LIMIT,
    "INTERNAL": FailureKind.AVAILABILITY,
    "SERVICE_AVAILABILITY": FailureKind.AVAILABILITY,
}


def _write_error_outcome(errors: list[Any]) -> FailureKind | None:
    outcome = None
    for error in errors:
        try:
            fields = _object(error)
            if not _string(fields, "message").strip():
                return None
            current = _ERROR_CLASSES.get(_string(_object(fields.get("extensions")), "errorClass"))
        except (ValueError, TypeError):
            return None
        if current is None or (outcome is not None and outcome is not current):
            return None
        outcome = current
    return outcome


def _json(body: bytes) -> Any:
    return json.loads(body.decode("utf-8", errors="replace"), parse_constant=_reject_non_json_number)


def _reject_non_json_number(_: str) -> None:
    raise ValueError("Braintree returned a non-JSON number")


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    try:
        fields = _raw_fields(response.body)
    except (ValueError, TypeError, RecursionError):
        return False
    if fields.get("success") == "true":
        return False
    if any(fields.get(key) not in (None, "null", "{}", "[]") for key in ("data", "result", "results")):
        return False
    return any(
        fields.get(key) not in (None, "null", '""', "[]", "{}")
        for key in ("code", "message", "error", "errors", "errorInfo")
    )


_JSON_SPACE = re.compile(r"[ \t\r\n]*")


def _raw_fields(body: bytes) -> dict[str, str]:
    # The refusal contract distinguishes exact empty JSON tokens.
    text = body.decode("utf-8", errors="replace").strip(" \t\r\n")
    if not isinstance(_json(body), dict):
        return {}
    decoder = json.JSONDecoder()
    fields = {}
    position = _skip_json_space(text, 1)
    while text[position] != "}":
        key, position = decoder.raw_decode(text, position)
        start = _skip_json_space(text, _skip_json_space(text, position) + 1)
        _, end = decoder.raw_decode(text, start)
        fields[key] = text[start:end]
        position = _skip_json_space(text, end)
        if text[position] == ",":
            position = _skip_json_space(text, position + 1)
    return fields


def _skip_json_space(text: str, position: int) -> int:
    match = _JSON_SPACE.match(text, position)
    return match.end() if match is not None else position
