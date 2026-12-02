# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Adyen checkout and modification operations with Go-compatible provider decisions."""

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, TypeGuard, TypeVar
from urllib.parse import urlsplit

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
    CANCEL_PAYMENT_DEFINITION,
    CAPTURE_PAYMENT_DEFINITION,
    CREATE_PAYMENT_LINK_DEFINITION,
    EXPIRE_PAYMENT_LINK_DEFINITION,
    LIST_PAYMENT_METHODS_DEFINITION,
    LOOKUP_CARD_BRANDS_BY_BIN_DEFINITION,
    REFUND_PAYMENT_DEFINITION,
    REVERSE_PAYMENT_DEFINITION,
    UPDATE_AUTHORISED_AMOUNT_DEFINITION,
)
from .client import Client, _decode_payment_link, _Exchange, _valid_payment_link_id
from .models import (
    AvailablePaymentMethod,
    CardBrand,
    CardBrands,
    CreatedPaymentLink,
    CreatePaymentLinkInput,
    ExpirePaymentLinkInput,
    ListPaymentMethodsInput,
    LookupCardBrandsByBINInput,
    PaymentLinkStatus,
    PaymentMethodPage,
    PaymentModificationInput,
    PaymentModificationReceipt,
    PaymentReferenceModificationInput,
)


class LookupCardBrandsByBINOperation:
    """Look up the supported schemes for a six-digit issuer BIN."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LOOKUP_CARD_BRANDS_BY_BIN_DEFINITION

    async def invoke(self, call: Call, input: LookupCardBrandsByBINInput) -> QueryAttempt[CardBrands]:
        """Look up the supported schemes for a six-digit issuer BIN."""
        return await _lookup_card_brands_by_bin(self._client, call, input)


class CapturePaymentOperation:
    """Request capture of an authorized payment."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CAPTURE_PAYMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: PaymentModificationInput
    ) -> MutationAttempt[PaymentModificationReceipt]:
        """Request capture of an authorized payment."""
        return await _capture_payment(self._client, call, input)


class CancelPaymentOperation:
    """Request cancellation of an authorized payment."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CANCEL_PAYMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: PaymentReferenceModificationInput
    ) -> MutationAttempt[PaymentModificationReceipt]:
        """Request cancellation of an authorized payment."""
        return await _cancel_payment(self._client, call, input)


class RefundPaymentOperation:
    """Request a refund for a captured payment."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return REFUND_PAYMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: PaymentModificationInput
    ) -> MutationAttempt[PaymentModificationReceipt]:
        """Request a refund for a captured payment."""
        return await _refund_payment(self._client, call, input)


class ReversePaymentOperation:
    """Request reversal of a payment."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return REVERSE_PAYMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: PaymentReferenceModificationInput
    ) -> MutationAttempt[PaymentModificationReceipt]:
        """Request reversal of a payment."""
        return await _reverse_payment(self._client, call, input)


class UpdateAuthorisedAmountOperation:
    """Set the new amount of an authorized payment."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return UPDATE_AUTHORISED_AMOUNT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: PaymentModificationInput
    ) -> MutationAttempt[PaymentModificationReceipt]:
        """Set the new amount of an authorized payment."""
        return await _update_authorised_amount(self._client, call, input)


class ListPaymentMethodsOperation:
    """List the methods available for a proposed payment."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LIST_PAYMENT_METHODS_DEFINITION

    async def invoke(self, call: Call, input: ListPaymentMethodsInput) -> QueryAttempt[PaymentMethodPage]:
        """List the methods available for a proposed payment."""
        return await _list_payment_methods(self._client, call, input)


class CreatePaymentLinkOperation:
    """Create a hosted Adyen payment link."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CREATE_PAYMENT_LINK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreatePaymentLinkInput) -> MutationAttempt[CreatedPaymentLink]:
        """Create a hosted Adyen payment link."""
        return await _create_payment_link(self._client, call, input)


class ExpirePaymentLinkOperation:
    """Set an existing payment link to expired."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return EXPIRE_PAYMENT_LINK_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: ExpirePaymentLinkInput) -> MutationAttempt[PaymentLinkStatus]:
        """Set an existing payment link to expired."""
        return await _expire_payment_link(self._client, call, input)


Output = TypeVar("Output")
_PSP_REFERENCE = re.compile(r"[A-Za-z0-9]{16,64}")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


async def _lookup_card_brands_by_bin(
    client: Client,
    call: Call,
    input: LookupCardBrandsByBINInput,
) -> QueryAttempt[CardBrands]:
    operation = "lookupCardBrandsByBIN"
    if (
        not _merchant(input.merchant_account)
        or not re.fullmatch(r"[0-9]{6}", input.issuer_bin)
        or not _country(input.country_code)
    ):
        return _query_branch(operation, "defect", CardBrands(), FailureKind.VALIDATION)
    payload = {"merchantAccount": input.merchant_account, "cardNumber": input.issuer_bin}
    if input.country_code:
        payload["countryCode"] = input.country_code
    return await _query(client, call, operation, "/cardDetails", payload, "found", CardBrands(), _card_brands)


async def _list_payment_methods(
    client: Client,
    call: Call,
    input: ListPaymentMethodsInput,
) -> QueryAttempt[PaymentMethodPage]:
    operation = "listPaymentMethods"
    if (
        not _merchant(input.merchant_account)
        or not _amount(input.currency_code, input.amount_minor_units)
        or not _country(input.country_code)
    ):
        return _query_branch(operation, "defect", PaymentMethodPage(), FailureKind.VALIDATION)
    return await _query(
        client,
        call,
        operation,
        "/paymentMethods",
        _checkout_payload(input),
        "listed",
        PaymentMethodPage(),
        _payment_methods,
    )


async def _query(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    payload: dict[str, Any],
    branch: str,
    empty: Output,
    decode: Callable[[bytes], Output],
) -> QueryAttempt[Output]:
    response = await client._exchange(call, "POST", path, payload)
    if response.error == "credential":
        return _query_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
    retry_kind = _temporary_failure(response)
    if retry_kind:
        return QueryAttempt.retry(_cause(operation, retry_kind), response.retry_after)
    if response.status != 200:
        return _query_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if response.error == "too_large":
        return _query_branch(operation, "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE)
    if response.error:
        return QueryAttempt.retry(_cause(operation, FailureKind.TRANSPORT))
    try:
        return QueryAttempt.branch_result(branch, decode(response.body), Receipt())
    except ValueError:
        return _query_branch(operation, "invalidResponse", empty, FailureKind.PROTOCOL)


async def _create_payment_link(
    client: Client,
    call: Call,
    input: CreatePaymentLinkInput,
) -> MutationAttempt[CreatedPaymentLink]:
    operation = "createPaymentLink"
    empty = CreatedPaymentLink()
    if (
        not _merchant(input.merchant_account)
        or not _bounded_text(input.reference, 80, required=True)
        or not _amount(input.currency_code, input.amount_minor_units)
        or not _country(input.country_code)
        or not _valid_idempotency_key(call)
    ):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    payload = {**_checkout_payload(input), "reference": input.reference}
    response = await client._exchange(call, "POST", "/paymentLinks", payload, uses_idempotency_key=True)

    def decode(body: bytes) -> tuple[CreatedPaymentLink, str]:
        document = _document(_json(body))
        amount = _document(document.get("amount"))
        id, url = document.get("id"), document.get("url")
        if (
            not isinstance(id, str)
            or not _valid_payment_link_id(id)
            or document.get("status") != "active"
            or amount.get("currency") != input.currency_code
            or type(amount.get("value")) is not int
            or amount["value"] != input.amount_minor_units
            or not _hosted_url(url)
        ):
            raise ValueError("invalid Adyen payment link")
        return CreatedPaymentLink(id, "active", input.currency_code, input.amount_minor_units, url), id

    return _write(call, operation, response, 201, "created", empty, decode, classifies_size=True)


async def _expire_payment_link(
    client: Client,
    call: Call,
    input: ExpirePaymentLinkInput,
) -> MutationAttempt[PaymentLinkStatus]:
    operation = "expirePaymentLink"
    empty = PaymentLinkStatus()
    id = input.payment_link_id
    if not _valid_payment_link_id(id):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    response = await client._exchange(call, "PATCH", "/paymentLinks/" + id, {"status": "expired"})

    def decode(body: bytes) -> tuple[PaymentLinkStatus, str]:
        status = _decode_payment_link(body, id)
        if status.status != "expired":
            raise ValueError("Adyen did not confirm expiry")
        return status, id

    return _write(
        call, operation, response, 200, "expired", empty, decode, has_not_found=True, classifies_size=True
    )


async def _capture_payment(
    client: Client,
    call: Call,
    input: PaymentModificationInput,
) -> MutationAttempt[PaymentModificationReceipt]:
    return await _modify(client, call, "capturePayment", "captures", input)


async def _cancel_payment(
    client: Client,
    call: Call,
    input: PaymentReferenceModificationInput,
) -> MutationAttempt[PaymentModificationReceipt]:
    return await _modify(client, call, "cancelPayment", "cancels", input)


async def _refund_payment(
    client: Client,
    call: Call,
    input: PaymentModificationInput,
) -> MutationAttempt[PaymentModificationReceipt]:
    return await _modify(client, call, "refundPayment", "refunds", input)


async def _reverse_payment(
    client: Client,
    call: Call,
    input: PaymentReferenceModificationInput,
) -> MutationAttempt[PaymentModificationReceipt]:
    return await _modify(client, call, "reversePayment", "reversals", input)


async def _update_authorised_amount(
    client: Client,
    call: Call,
    input: PaymentModificationInput,
) -> MutationAttempt[PaymentModificationReceipt]:
    return await _modify(client, call, "updateAuthorisedAmount", "amountUpdates", input)


async def _modify(
    client: Client,
    call: Call,
    operation: str,
    endpoint: str,
    input: PaymentModificationInput | PaymentReferenceModificationInput,
) -> MutationAttempt[PaymentModificationReceipt]:
    empty = PaymentModificationReceipt()
    if (
        not _merchant(input.merchant_account)
        or not _PSP_REFERENCE.fullmatch(input.payment_psp_reference)
        or not _bounded_text(input.reference, 80)
        or not _valid_idempotency_key(call)
    ):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    payload: dict[str, Any] = {"merchantAccount": input.merchant_account}
    if input.reference:
        payload["reference"] = input.reference
    if isinstance(input, PaymentModificationInput):
        if not _amount(input.currency_code, input.amount_minor_units):
            return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
        payload["amount"] = {"currency": input.currency_code, "value": input.amount_minor_units}
    path = f"/payments/{input.payment_psp_reference}/{endpoint}"
    response = await client._exchange(call, "POST", path, payload, uses_idempotency_key=True)

    def decode(body: bytes) -> tuple[PaymentModificationReceipt, str]:
        document = _document(_json(body))
        id = document.get("pspReference")
        if (
            document.get("merchantAccount") != input.merchant_account
            or document.get("paymentPspReference") != input.payment_psp_reference
            or not isinstance(id, str)
            or not _PSP_REFERENCE.fullmatch(id)
            or document.get("status") != "received"
        ):
            raise ValueError("invalid Adyen modification receipt")
        return PaymentModificationReceipt(input.payment_psp_reference, id, "received"), id

    return _write(call, operation, response, 201, "received", empty, decode)


def _write(
    call: Call,
    operation: str,
    response: _Exchange,
    success_status: int,
    branch: str,
    empty: Output,
    decode: Callable[[bytes], tuple[Output, str]],
    *,
    has_not_found: bool = False,
    classifies_size: bool = False,
) -> MutationAttempt[Output]:
    is_first_attempt = call.context is None or call.context.attempt <= 1
    if response.error == "credential":
        if is_first_attempt:
            return _mutation_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
        return _retry(operation, FailureKind.AUTHENTICATION)
    kind = _temporary_failure(response)
    if kind:
        return _retry(operation, kind, response.retry_after)
    if response.status != success_status:
        if is_first_attempt and _definite_refusal(response):
            if response.status == 404 and has_not_found:
                return _mutation_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
            return _mutation_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        return _retry(operation, FailureKind.TRANSPORT)
    if response.error == "too_large" and classifies_size:
        return _retry(operation, FailureKind.RESPONSE_TOO_LARGE)
    if response.error:
        return _retry(operation, FailureKind.TRANSPORT)
    try:
        output, provider_id = decode(response.body)
    except ValueError:
        return _retry(operation, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result(
        branch,
        output,
        Receipt(
            call_id=call.id,
            idempotency_key=call.idempotency_key,
            provider="adyen",
            provider_object_id=provider_id,
            observed_at=datetime.now(UTC),
        ),
    )


def _definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        document = _document(_json(response.body))
        error = document.get("errorCode")
        return (
            type(document.get("status")) is int
            and document["status"] == response.status
            and isinstance(error, str)
            and bool(error)
            and document.get("id") in (None, "")
            and document.get("pspReference") in (None, "")
        )
    except ValueError:
        return False


def _temporary_failure(response: _Exchange) -> FailureKind | None:
    if response.error == "request":
        return FailureKind.TRANSPORT
    if response.status == 429:
        return FailureKind.RATE_LIMIT
    if response.status == 408 or response.status >= 500:
        return FailureKind.AVAILABILITY
    return None


def _checkout_payload(input: CreatePaymentLinkInput | ListPaymentMethodsInput) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "merchantAccount": input.merchant_account,
        "amount": {"currency": input.currency_code, "value": input.amount_minor_units},
    }
    if input.country_code:
        payload["countryCode"] = input.country_code
    return payload


def _card_brands(body: bytes) -> CardBrands:
    values = _document(_json(body)).get("brands")
    if not isinstance(values, list):
        raise ValueError("Adyen card brands are missing")
    brands = []
    for value in values:
        item = _document(value)
        code, supported = item.get("type"), item.get("supported")
        if not isinstance(code, str) or not _bounded_wire_code(code):
            raise ValueError("invalid Adyen card scheme code")
        if supported is None:
            supported = False
        if type(supported) is not bool:
            raise ValueError("invalid Adyen support flag")
        brands.append(CardBrand(code, supported))
    return CardBrands(tuple(brands))


def _bounded_wire_code(code: str) -> bool:
    return bool(code) and len(code.encode()) <= 64 and "\r" not in code and "\n" not in code


def _payment_methods(body: bytes) -> PaymentMethodPage:
    values = _document(_json(body)).get("paymentMethods")
    if not isinstance(values, list) or len(values) > 500:
        raise ValueError("invalid Adyen method list")
    methods = []
    for value in values:
        item = _document(value)
        code, name = item.get("type"), item.get("name")
        if not isinstance(code, str) or not code or not isinstance(name, str) or not name:
            raise ValueError("incomplete Adyen method")
        methods.append(AvailablePaymentMethod(code, name))
    return PaymentMethodPage(tuple(methods))


def _hosted_url(value: object) -> TypeGuard[str]:
    if not isinstance(value, str) or any(ord(character) < 32 for character in value):
        return False
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme == "https"
            and bool(parsed.hostname)
            and parsed.username is None
            and not parsed.fragment
        )
    except ValueError:
        return False


def _merchant(value: str) -> bool:
    return _bounded_text(value, 128, required=True)


def _bounded_text(value: str, limit: int, *, required: bool = False) -> bool:
    try:
        return (
            (not required or bool(value))
            and value.strip() == value
            and len(value.encode()) <= limit
            and "\r" not in value
            and "\n" not in value
        )
    except UnicodeEncodeError:
        return False


def _country(value: str) -> bool:
    return not value or re.fullmatch(r"[A-Z]{2}", value) is not None


def _amount(currency: str, value: int) -> bool:
    return re.fullmatch(r"[A-Z]{3}", currency) is not None and type(value) is int and 0 < value < 1 << 63


def _valid_idempotency_key(call: Call) -> bool:
    return bool(call.idempotency_key) and len(str(call.idempotency_key).encode()) <= 64


def _document(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    raise ValueError("Adyen response is not an object")


def _reject_constant(value: str) -> Any:
    raise ValueError("Adyen response contains a non-JSON number")


def _json(body: bytes) -> Any:
    return json.loads(body, parse_constant=_reject_constant)


def _cause(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "adyen", operation, f"Adyen {operation}: {kind.value.lower().replace('_', ' ')}")


def _query_branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _cause(operation, kind))


def _mutation_branch(
    operation: str, branch: str, empty: Output, kind: FailureKind
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _cause(operation, kind))


def _retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_cause(operation, kind), delay)
