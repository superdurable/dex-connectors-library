# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Wise profile, balance, quote, and transfer operations."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable
from datetime import datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions
from .client import Client, _Exchange, _valid_transfer_id
from .models import (
    BalancesOutput,
    BalanceSummary,
    CancelTransferInput,
    CreateBalanceInput,
    CreateQuoteInput,
    CreateTransferInput,
    ExchangeRate,
    ExchangeRatesOutput,
    GetBalanceInput,
    GetExchangeRatesInput,
    GetProfileInput,
    GetQuoteInput,
    ListBalancesInput,
    ListPayinCurrenciesInput,
    ListProfilesInput,
    ListRecipientsInput,
    PayinCurrenciesOutput,
    ProfilesOutput,
    ProfileSummary,
    QuoteSummary,
    RecipientsOutput,
    RecipientSummary,
    TransferStatus,
)

_Output = TypeVar("_Output")
_JSON = dict[str, Any]
_REFUSAL_STATUSES = (400, 401, 403, 404, 411, 413, 414, 415, 422)
_BALANCE_TYPES = ("STANDARD", "SAVINGS")
_UUID = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
_CURRENCY = re.compile(r"[A-Z]{3}")
_AMOUNT = re.compile(r"(?:[1-9][0-9]*(?:\.[0-9]{1,8})?|0\.[0-9]{0,7}[1-9])")


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Wise client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Wise client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Return the stable Call ID for one logical mutation."""
        return IdempotencyKey(call_id)


class ListProfilesOperation(_Query):
    """List accessible profile IDs and types without personal details."""

    _definition = definitions.LIST_PROFILES_DEFINITION

    async def invoke(self, call: Call, input: ListProfilesInput) -> QueryAttempt[ProfilesOutput]:
        """Run the operation through the authenticated client."""
        path = "/profiles" if _count(input.max_profiles) else None
        return await _read(
            self.client,
            call,
            path,
            "listed",
            ProfilesOutput(),
            lambda value: ProfilesOutput(
                tuple(_profile(item) for item in _array(value))[: input.max_profiles]
            ),
        )


class GetProfileOperation(_Query):
    """Get a profile ID and type without personal details."""

    _definition = definitions.GET_PROFILE_DEFINITION

    async def invoke(self, call: Call, input: GetProfileInput) -> QueryAttempt[ProfileSummary]:
        """Run the operation through the authenticated client."""
        path = f"/profiles/{input.profile_id}" if _valid_transfer_id(input.profile_id) else None
        return await _read(self.client, call, path, "found", ProfileSummary(), _profile)


class GetBalanceOperation(_Query):
    """Get one balance without bank account details."""

    _definition = definitions.GET_BALANCE_DEFINITION

    async def invoke(self, call: Call, input: GetBalanceInput) -> QueryAttempt[BalanceSummary]:
        """Run the operation through the authenticated client."""
        path = (
            f"/profiles/{input.profile_id}/balances/{input.balance_id}"
            if _valid_transfer_id(input.profile_id) and _valid_transfer_id(input.balance_id)
            else None
        )
        return await _read(self.client, call, path, "found", BalanceSummary(), _balance)


class CreateBalanceOperation(_Mutation):
    """Open a standard or savings balance with Wise idempotency."""

    _definition = definitions.CREATE_BALANCE_DEFINITION

    async def invoke(self, call: Call, input: CreateBalanceInput) -> MutationAttempt[BalanceSummary]:
        """Run the operation through the authenticated client."""
        key = str(call.idempotency_key or "")
        if (
            not _valid_transfer_id(input.profile_id)
            or not _CURRENCY.fullmatch(input.currency)
            or input.type not in _BALANCE_TYPES
            or (input.type == "SAVINGS" and not input.name.strip())
            or (input.type == "STANDARD" and input.name != "")
            or not _byte_limit(input.name, 100)
            or not _UUID.fullmatch(key)
        ):
            return _mutation_branch(
                call, "defect", BalanceSummary(), FailureKind.VALIDATION, "Wise balance input is invalid"
            )
        payload = {"currency": input.currency, "type": input.type}
        if input.name:
            payload["name"] = input.name
        result = await self.client._request(
            call,
            "POST",
            f"/profiles/{input.profile_id}/balances",
            json.dumps(payload).encode(),
            {"X-idempotence-uuid": key},
        )

        def parse(value: object) -> BalanceSummary:
            balance = _balance(value)
            return _confirmed(balance, balance.currency == input.currency and balance.type == input.type)

        return _decode_write(call, result, BalanceSummary(), "created", parse)


class ListBalancesOperation(_Query):
    """List balance IDs, currencies, types, and available amounts."""

    _definition = definitions.LIST_BALANCES_DEFINITION

    async def invoke(self, call: Call, input: ListBalancesInput) -> QueryAttempt[BalancesOutput]:
        """Run the operation through the authenticated client."""
        path = (
            f"/profiles/{input.profile_id}/balances?" + urlencode({"types": input.types})
            if _valid_transfer_id(input.profile_id) and input.types in (*_BALANCE_TYPES, "STANDARD,SAVINGS")
            else None
        )
        return await _read(
            self.client,
            call,
            path,
            "listed",
            BalancesOutput(),
            lambda value: BalancesOutput(tuple(_balance(item) for item in _array(value))),
        )


class ListAvailableBalanceCurrenciesOperation(_Query):
    """List currencies available for Wise balance accounts."""

    _definition = definitions.LIST_AVAILABLE_BALANCE_CURRENCIES_DEFINITION

    async def invoke(
        self, call: Call, input: ListPayinCurrenciesInput
    ) -> QueryAttempt[PayinCurrenciesOutput]:
        """Run the operation through the authenticated client."""
        path = (
            f"/borderless-accounts-configuration/profiles/{input.profile_id}/available-currencies"
            if _valid_transfer_id(input.profile_id)
            else None
        )
        return await _read(self.client, call, path, "listed", PayinCurrenciesOutput(), _currencies)


class ListPayinCurrenciesOperation(_Query):
    """List balance currencies with bank account details support."""

    _definition = definitions.LIST_PAYIN_CURRENCIES_DEFINITION

    async def invoke(
        self, call: Call, input: ListPayinCurrenciesInput
    ) -> QueryAttempt[PayinCurrenciesOutput]:
        """Run the operation through the authenticated client."""
        path = (
            f"/borderless-accounts-configuration/profiles/{input.profile_id}/payin-currencies"
            if _valid_transfer_id(input.profile_id)
            else None
        )
        return await _read(self.client, call, path, "listed", PayinCurrenciesOutput(), _currencies)


class ListRecipientsOperation(_Query):
    """List recipient IDs and currencies without bank details."""

    _definition = definitions.LIST_RECIPIENTS_DEFINITION

    async def invoke(self, call: Call, input: ListRecipientsInput) -> QueryAttempt[RecipientsOutput]:
        """Run the operation through the authenticated client."""
        path = (
            "/accounts?" + urlencode({"profileId": input.profile_id, "size": input.size})
            if _valid_transfer_id(input.profile_id) and _count(input.size)
            else None
        )
        return await _read(
            self.client,
            call,
            path,
            "listed",
            RecipientsOutput(),
            lambda value: RecipientsOutput(tuple(_recipient(item) for item in _array(value))),
        )


class GetExchangeRatesOperation(_Query):
    """Get the current rates for a currency pair."""

    _definition = definitions.GET_EXCHANGE_RATES_DEFINITION

    async def invoke(self, call: Call, input: GetExchangeRatesInput) -> QueryAttempt[ExchangeRatesOutput]:
        """Run the operation through the authenticated client."""
        path = (
            "/rates?" + urlencode({"source": input.source, "target": input.target})
            if _valid_pair(input.source, input.target)
            else None
        )
        return await _read(
            self.client,
            call,
            path,
            "listed",
            ExchangeRatesOutput(),
            lambda value: ExchangeRatesOutput(tuple(_rate(item) for item in _array(value))),
        )


class CreateQuoteOperation(_Mutation):
    """Create a profile quote for one currency pair and amount."""

    _definition = definitions.CREATE_QUOTE_DEFINITION

    async def invoke(self, call: Call, input: CreateQuoteInput) -> MutationAttempt[QuoteSummary]:
        """Run the operation through the authenticated client."""
        return await _create_quote(self.client, call, input)


class GetQuoteOperation(_Query):
    """Get an authenticated quote without account details."""

    _definition = definitions.GET_QUOTE_DEFINITION

    async def invoke(self, call: Call, input: GetQuoteInput) -> QueryAttempt[QuoteSummary]:
        """Run the operation through the authenticated client."""
        path = (
            f"/profiles/{input.profile_id}/quotes/{input.quote_id}"
            if _valid_transfer_id(input.profile_id) and _UUID.fullmatch(input.quote_id)
            else None
        )
        return await _read(self.client, call, path, "found", QuoteSummary(), _quote)


class CreateTransferOperation(_Mutation):
    """Create an unfunded transfer using a stable customer transaction ID."""

    _definition = definitions.CREATE_TRANSFER_DEFINITION

    async def invoke(self, call: Call, input: CreateTransferInput) -> MutationAttempt[TransferStatus]:
        """Run the operation through the authenticated client."""
        key = str(call.idempotency_key or "")
        if (
            not _UUID.fullmatch(input.quote_id)
            or not _valid_transfer_id(input.recipient_id)
            or not _UUID.fullmatch(key)
            or not _byte_limit(input.reference, 200)
            or not _byte_limit(input.transfer_purpose, 100)
        ):
            return _mutation_branch(
                call, "defect", TransferStatus(), FailureKind.VALIDATION, "Wise transfer input is invalid"
            )
        payload: _JSON = {
            "quoteUuid": input.quote_id,
            "targetAccount": int(input.recipient_id),
            "customerTransactionId": key,
        }
        details = {"reference": input.reference, "transferPurpose": input.transfer_purpose}
        if input.reference or input.transfer_purpose:
            payload["details"] = {field: value for field, value in details.items() if value}
        result = await self.client._request(call, "POST", "/transfers", json.dumps(payload).encode())
        return _decode_write(call, result, TransferStatus(), "created", _transfer)


class CancelTransferOperation(_Mutation):
    """Cancel an unfunded transfer when Wise permits cancellation."""

    _definition = definitions.CANCEL_TRANSFER_DEFINITION

    async def invoke(self, call: Call, input: CancelTransferInput) -> MutationAttempt[TransferStatus]:
        """Run the operation through the authenticated client."""
        if not _valid_transfer_id(input.transfer_id):
            return _mutation_branch(
                call, "defect", TransferStatus(), FailureKind.VALIDATION, "Wise transfer ID is invalid"
            )
        path = f"/transfers/{input.transfer_id}"
        result = await self.client._request(call, "PUT", path + "/cancel")

        def parse(value: object) -> TransferStatus:
            return _transfer(value, input.transfer_id, cancelled=True)

        if result.status == 409 and (not result.error or result.error == "too_large"):
            readback = await self.client._request(call, "GET", path)
            if not readback.error and readback.status == 200:
                try:
                    return MutationAttempt.branch_result(
                        "cancelled", parse(json.loads(readback.body)), Receipt()
                    )
                except ValueError:
                    pass
            return MutationAttempt.retry(
                _failure(call, FailureKind.CONFLICT, "Wise cancellation could not be confirmed")
            )
        return _decode_write(call, result, TransferStatus(), "cancelled", parse)


def _object(value: object) -> _JSON:
    if not isinstance(value, dict):
        raise ValueError("Wise object is missing")
    return value


def _array(value: object) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("Wise list is missing")
    return value


def _text(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Wise text field is invalid")
    return value


def _number(value: object) -> float:
    if value is None:
        return 0.0
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Wise numeric field is invalid")
    try:
        number = float(value)
    except OverflowError as error:
        raise ValueError("Wise numeric field is out of range") from error
    if not math.isfinite(number):
        raise ValueError("Wise numeric field is out of range")
    return number


def _numeric_id(value: object) -> str:
    if type(value) is not int or not 0 < value < 1 << 63:
        raise ValueError("Wise numeric ID is invalid")
    return str(value)


def _count(value: int) -> bool:
    return type(value) is int and 1 <= value <= 100


def _byte_limit(value: str, max_bytes: int) -> bool:
    return isinstance(value, str) and len(value.encode("utf-8", errors="replace")) <= max_bytes


def _valid_pair(source: str, target: str) -> bool:
    return bool(source != target and _CURRENCY.fullmatch(source) and _CURRENCY.fullmatch(target))


def _currencies(value: object) -> PayinCurrenciesOutput:
    return PayinCurrenciesOutput(tuple(_currency(item) for item in _array(value)))


def _profile(value: object) -> ProfileSummary:
    record = _object(value)
    profile_type = _text(record.get("type"))
    if not profile_type.strip():
        raise ValueError("Wise profile type is missing")
    return ProfileSummary(_numeric_id(record.get("id")), profile_type)


def _currency(value: object) -> str:
    code = _text(value)
    if not _CURRENCY.fullmatch(code):
        raise ValueError("Wise currency is invalid")
    return code


def _balance(value: object) -> BalanceSummary:
    record = _object(value)
    amount = record.get("amount")
    available = _number(_object(amount).get("value")) if amount is not None else 0.0
    balance_type = _text(record.get("type"))
    if balance_type not in _BALANCE_TYPES or available < 0:
        raise ValueError("Wise balance fields are invalid")
    return BalanceSummary(
        _numeric_id(record.get("id")), _currency(record.get("currency")), balance_type, available
    )


def _recipient(value: object) -> RecipientSummary:
    record = _object(value)
    active = record.get("active")
    if active is not None and not isinstance(active, bool):
        raise ValueError("Wise recipient active flag is invalid")
    return RecipientSummary(_numeric_id(record.get("id")), _currency(record.get("currency")), bool(active))


def _rate(value: object) -> ExchangeRate:
    record = _object(value)
    rate, time = _number(record.get("rate")), _text(record.get("time"))
    if rate <= 0 or not time.strip():
        raise ValueError("Wise rate or timestamp is invalid")
    return ExchangeRate(_currency(record.get("source")), _currency(record.get("target")), rate, time)


def _quote(value: object) -> QuoteSummary:
    record = _object(value)
    identifier = _text(record.get("id"))
    if not _UUID.fullmatch(identifier):
        raise ValueError("Wise quote ID is invalid")
    return QuoteSummary(
        identifier, _currency(record.get("sourceCurrency")), _currency(record.get("targetCurrency"))
    )


def _transfer(value: object, expected_id: str | None = None, *, cancelled: bool = False) -> TransferStatus:
    record = _object(value)
    identifier = _numeric_id(record.get("id"))
    source, status = _text(record.get("sourceCurrency")), _text(record.get("status"))
    if (
        (expected_id is not None and identifier != expected_id)
        or len(source.encode()) != 3
        or not status.strip()
    ):
        raise ValueError("Wise transfer identity, currency, or status is invalid")
    if cancelled and status != "cancelled":
        raise ValueError("Wise did not confirm cancellation")
    return TransferStatus(identifier, source, status)


def _failure(call: Call, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "wise", call.operation.operation_id, message)


async def _read(
    client: Client,
    call: Call,
    path: str | None,
    branch: str,
    empty: _Output,
    parse: Callable[[object], _Output],
) -> QueryAttempt[_Output]:
    def terminal(name: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(name, empty, Receipt(), _failure(call, kind, message))

    if path is None:
        return terminal("defect", FailureKind.VALIDATION, "Wise input is invalid")
    result = await client._request(call, "GET", path)
    if result.error == "credential":
        return terminal("defect", FailureKind.AUTHENTICATION, "Wise credentials are unavailable or invalid")
    if result.error == "request":
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT, "Wise request failed"))
    if result.status == 429:
        return QueryAttempt.retry(
            _failure(call, FailureKind.RATE_LIMIT, "Wise rate limited the request"), result.retry_after
        )
    if result.status == 408 or result.status >= 500:
        return QueryAttempt.retry(
            _failure(call, FailureKind.AVAILABILITY, "Wise is temporarily unavailable"), result.retry_after
        )
    if result.status == 404 and branch == "found":
        return terminal("notFound", FailureKind.NOT_FOUND, "Wise did not expose the resource")
    if result.status != 200:
        return terminal("providerRejected", FailureKind.PROVIDER_REJECTION, "Wise rejected the request")
    if result.error == "too_large":
        return terminal("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Wise response exceeded the limit")
    if result.error:
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT, "Wise response was interrupted"))
    try:
        return QueryAttempt.branch_result(branch, parse(json.loads(result.body)), Receipt())
    except ValueError:
        return terminal("invalidResponse", FailureKind.PROTOCOL, "Wise returned an invalid resource")


def _definite_refusal(result: _Exchange) -> bool:
    if result.error or result.status not in _REFUSAL_STATUSES:
        return False
    try:
        document = _object(json.loads(result.body))
        if (
            any(field in document for field in ("id", "quote", "balance", "transfer"))
            or document.get("data") is not None
        ):
            return False
        errors = _array(document.get("errors"))
        parsed = []
        for error in errors:
            detail = {} if error is None else _object(error)
            parsed.append((_text(detail.get("code")), _text(detail.get("message"))))
        return bool(parsed and any(parsed[0]))
    except ValueError:
        return False


def _mutation_branch(
    call: Call, name: str, output: _Output, kind: FailureKind, message: str
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(name, output, Receipt(), _failure(call, kind, message))


def _mutation_failure(
    call: Call,
    result: _Exchange,
    empty: _Output,
) -> MutationAttempt[_Output] | None:
    if result.error == "credential":
        return _mutation_branch(
            call, "defect", empty, FailureKind.AUTHENTICATION, "Wise credentials are unavailable or invalid"
        )
    if result.error == "request":
        return MutationAttempt.retry(_failure(call, FailureKind.TRANSPORT, "Wise request failed"))
    if result.status in (408, 429) or result.status >= 500:
        kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
        return MutationAttempt.retry(
            _failure(call, kind, "Wise is temporarily unavailable"), result.retry_after
        )
    if result.error and result.error != "too_large":
        return MutationAttempt.retry(_failure(call, FailureKind.TRANSPORT, "Wise response was interrupted"))
    return None


def _decode_write(
    call: Call,
    result: _Exchange,
    empty: _Output,
    branch: str,
    parse: Callable[[object], _Output],
) -> MutationAttempt[_Output]:
    failure = _mutation_failure(call, result, empty)
    if failure is not None:
        return failure
    success = result.status in ((200,) if branch == "cancelled" else (200, 201))
    if not success:
        if not _definite_refusal(result):
            return MutationAttempt.retry(
                _failure(call, FailureKind.AVAILABILITY, "Wise mutation outcome is unconfirmed")
            )
        if result.status == 404 and branch == "cancelled":
            return _mutation_branch(
                call, "notFound", empty, FailureKind.NOT_FOUND, "Wise did not expose the transfer"
            )
        return _mutation_branch(
            call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION, "Wise rejected the mutation"
        )
    if result.error == "too_large":
        return MutationAttempt.retry(
            _failure(call, FailureKind.RESPONSE_TOO_LARGE, "Wise response exceeded the limit")
        )
    try:
        return MutationAttempt.branch_result(branch, parse(json.loads(result.body)), Receipt())
    except ValueError:
        return MutationAttempt.retry(
            _failure(call, FailureKind.PROTOCOL, "Wise returned an invalid mutation result")
        )


def _confirmed(value: _Output, matches: bool) -> _Output:
    if not matches:
        raise ValueError("Wise mutation result does not match its request")
    return value


async def _create_quote(client: Client, call: Call, input: CreateQuoteInput) -> MutationAttempt[QuoteSummary]:
    empty = QuoteSummary()
    if (
        not _valid_transfer_id(input.profile_id)
        or not _CURRENCY.fullmatch(input.source_currency)
        or not _CURRENCY.fullmatch(input.target_currency)
        or input.source_currency == input.target_currency
        or input.amount_side not in ("source", "target")
        or not _AMOUNT.fullmatch(input.amount)
    ):
        return _mutation_branch(call, "defect", empty, FailureKind.VALIDATION, "Wise quote input is invalid")

    def retry(kind: FailureKind, delay: float = 0) -> MutationAttempt[QuoteSummary]:
        return MutationAttempt.retry(_failure(call, kind, "Wise quote request may be retried"), delay)

    try:
        fence = Fence(
            call,
            definitions.CREATE_QUOTE_DEFINITION.step_defaults.execute_method_timeout,
            max_sends=call.max_sends,
        )
    except ValueError:
        return _mutation_branch(
            call, "defect", empty, FailureKind.LOCAL_DEFECT, "Wise quote dispatch is invalid"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return retry(FailureKind.AVAILABILITY)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(
            empty, _failure(call, FailureKind.TRANSPORT, "Wise quote may have been created"), Receipt()
        )

    currencies = json.dumps(
        {"sourceCurrency": input.source_currency, "targetCurrency": input.target_currency}
    )
    # Keep the validated decimal token exact on the wire.
    payload = (currencies[:-1] + f',"{input.amount_side}Amount":{input.amount}' + "}").encode()

    async def send(_: datetime) -> _Exchange:
        return await client._request(call, "POST", f"/profiles/{input.profile_id}/quotes", payload)

    try:
        result = await fence.dispatch(send)
        if result.error == "credential":
            if decision.prior_send_upper_bound == 0:
                await fence.record_not_sent()
            return retry(FailureKind.AUTHENTICATION)
        if result.status in (429, 503):
            await fence.record_can_resend()
            return retry(FailureKind.AVAILABILITY, result.retry_after)
        if (
            result.error == "request"
            or result.status == 408
            or result.status >= 500
            or (result.error and not result.status)
        ):
            return retry(FailureKind.AVAILABILITY, result.retry_after)
        if result.status not in (200, 201):
            if decision.prior_send_upper_bound or not _definite_refusal(result):
                return retry(FailureKind.AVAILABILITY, result.retry_after)
            await fence.record_can_resend()
            return _mutation_branch(
                call,
                "providerRejected",
                empty,
                FailureKind.PROVIDER_REJECTION,
                "Wise rejected quote creation",
            )
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
        return retry(FailureKind.AVAILABILITY)
    try:
        quote = _quote(json.loads(result.body))
        if quote.source_currency == input.source_currency and quote.target_currency == input.target_currency:
            return MutationAttempt.branch_result("created", quote, Receipt())
    except ValueError:
        return retry(FailureKind.PROTOCOL)
    return retry(FailureKind.PROTOCOL)
