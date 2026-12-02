# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Typed Recurly operations and write confirmation."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable
from typing import Any, TypeVar
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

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

from . import client as transport
from ._generated import definitions
from .models import (
    AccountIdentity,
    AccountLifecycle,
    AccountPage,
    AccountTimeZone,
    CancelSubscriptionInput,
    CreateAccountInput,
    CreatePlanInput,
    DeletedPlan,
    DeletePlanInput,
    GetInvoiceInput,
    GetPlanInput,
    GetSubscriptionInput,
    InvoicePage,
    InvoiceSummary,
    ListAccountsInput,
    ListInvoicesInput,
    ListPlansInput,
    ListSubscriptionsInput,
    PlanPage,
    PlanSummary,
    ReactivateAccountInput,
    ReactivateSubscriptionInput,
    RenamePlanInput,
    SetAccountTimeZoneInput,
    SubscriptionPage,
    SubscriptionSummary,
)

Output = TypeVar("Output")
Item = TypeVar("Item")


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: transport.Client) -> None:
        """Bind the authenticated Recurly client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: transport.Client) -> None:
        """Bind the authenticated Recurly client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the stable Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))


class ListInvoicesOperation(_Query):
    """List one bounded page of invoice states."""

    _definition = definitions.LIST_INVOICES_DEFINITION

    async def invoke(self, call: Call, input: ListInvoicesInput) -> QueryAttempt[InvoicePage]:
        """List one bounded page of invoice states."""
        return await _list(
            self._client, call, "listInvoices", "/invoices", input.limit, InvoicePage(), _invoice, InvoicePage
        )


class GetInvoiceOperation(_Query):
    """Read one invoice state by ID."""

    _definition = definitions.GET_INVOICE_DEFINITION

    async def invoke(self, call: Call, input: GetInvoiceInput) -> QueryAttempt[InvoiceSummary]:
        """Read one invoice state by ID."""
        return await _get(
            self._client,
            call,
            "getInvoice",
            "/invoices",
            input.invoice_id,
            InvoiceSummary(),
            _invoice,
            lambda value: value.id == input.invoice_id,
        )


class ListPlansOperation(_Query):
    """List one bounded page of plan identities."""

    _definition = definitions.LIST_PLANS_DEFINITION

    async def invoke(self, call: Call, input: ListPlansInput) -> QueryAttempt[PlanPage]:
        """List one bounded page of plan identities."""
        return await _list(
            self._client, call, "listPlans", "/plans", input.limit, PlanPage(), _plan, PlanPage
        )


class GetPlanOperation(_Query):
    """Read one plan identity by ID or code."""

    _definition = definitions.GET_PLAN_DEFINITION

    async def invoke(self, call: Call, input: GetPlanInput) -> QueryAttempt[PlanSummary]:
        """Read one plan identity by ID or code."""
        return await _get(
            self._client,
            call,
            "getPlan",
            "/plans",
            input.plan_id,
            PlanSummary(),
            _plan,
            lambda value: _plan_matches(value, input.plan_id),
        )


class CreatePlanOperation(_Mutation):
    """Create a fixed-price plan with a call-derived unique code."""

    _definition = definitions.CREATE_PLAN_DEFINITION

    async def invoke(self, call: Call, input: CreatePlanInput) -> MutationAttempt[PlanSummary]:
        """Create a fixed-price plan with a call-derived unique code."""
        name = "createPlan"
        empty = PlanSummary()
        if (
            not re.fullmatch(r"[a-z0-9_-]{1,12}", input.code_prefix)
            or not _valid_name(input.name)
            or not re.fullmatch(r"[A-Z]{3}", input.currency_code)
            or not math.isfinite(input.unit_amount)
            or not 0 <= input.unit_amount <= 1_000_000
            or input.interval_unit not in ("days", "months")
            or type(input.interval_length) is not int
            or not 1 <= input.interval_length < 1 << 63
        ):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        code = _derived_code(input.code_prefix, call)
        if code is None:
            return _write_branch(name, "defect", empty, FailureKind.LOCAL_DEFECT)
        fields = {
            "code": code,
            "name": input.name,
            "pricing_model": "fixed",
            "currencies": [{"currency": input.currency_code, "unit_amount": input.unit_amount}],
            "interval_unit": input.interval_unit,
            "interval_length": input.interval_length,
        }
        return await _write(
            self._client,
            call,
            name,
            "POST",
            "/plans",
            fields,
            empty,
            "created",
            _plan,
            lambda value: value.code == code and value.name == input.name,
            read_back=f"/plans/code-{code}",
        )


class RenamePlanOperation(_Mutation):
    """Replace a plan's displayed name."""

    _definition = definitions.RENAME_PLAN_DEFINITION

    async def invoke(self, call: Call, input: RenamePlanInput) -> MutationAttempt[PlanSummary]:
        """Replace a plan's displayed name."""
        name = "renamePlan"
        empty = PlanSummary()
        if not transport._valid_account_id(input.plan_id) or not _valid_name(input.name):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        return await _write(
            self._client,
            call,
            name,
            "PUT",
            f"/plans/{input.plan_id}",
            {"name": input.name},
            empty,
            "renamed",
            _plan,
            lambda value: _plan_matches(value, input.plan_id) and value.name == input.name,
        )


class DeletePlanOperation(_Mutation):
    """Remove a plan from future use."""

    _definition = definitions.DELETE_PLAN_DEFINITION

    async def invoke(self, call: Call, input: DeletePlanInput) -> MutationAttempt[DeletedPlan]:
        """Remove a plan from future use."""
        name = "deletePlan"
        empty = DeletedPlan()
        if not transport._valid_account_id(input.plan_id):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        response = await self._client._send(call, "DELETE", f"/plans/{input.plan_id}")
        failure = _request_failure(name, response, empty)
        if failure is not None:
            return failure
        definite = _definite_refusal(response)
        if response.status in (200, 204) or response.status == 404 and definite:
            return MutationAttempt.branch_result("deleted", DeletedPlan(input.plan_id), Receipt())
        if definite:
            return _write_branch(name, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        return _write_retry(name, FailureKind.TRANSPORT)


class ListSubscriptionsOperation(_Query):
    """List one bounded page of subscription states."""

    _definition = definitions.LIST_SUBSCRIPTIONS_DEFINITION

    async def invoke(self, call: Call, input: ListSubscriptionsInput) -> QueryAttempt[SubscriptionPage]:
        """List one bounded page of subscription states."""
        return await _list(
            self._client,
            call,
            "listSubscriptions",
            "/subscriptions",
            input.limit,
            SubscriptionPage(),
            _subscription,
            SubscriptionPage,
        )


class GetSubscriptionOperation(_Query):
    """Read one subscription state by ID."""

    _definition = definitions.GET_SUBSCRIPTION_DEFINITION

    async def invoke(self, call: Call, input: GetSubscriptionInput) -> QueryAttempt[SubscriptionSummary]:
        """Read one subscription state by ID."""
        return await _get(
            self._client,
            call,
            "getSubscription",
            "/subscriptions",
            input.subscription_id,
            SubscriptionSummary(),
            _subscription,
            lambda value: value.id == input.subscription_id,
        )


class CancelSubscriptionOperation(_Mutation):
    """Cancel a subscription at its term end."""

    _definition = definitions.CANCEL_SUBSCRIPTION_DEFINITION

    async def invoke(
        self, call: Call, input: CancelSubscriptionInput
    ) -> MutationAttempt[SubscriptionSummary]:
        """Cancel a subscription at its term end."""
        return await _change_subscription(
            self._client,
            call,
            "cancelSubscription",
            input.subscription_id,
            "cancel",
            "cancelled",
            ("canceled", "failed"),
        )


class ReactivateSubscriptionOperation(_Mutation):
    """Reactivate a cancelled subscription before expiration."""

    _definition = definitions.REACTIVATE_SUBSCRIPTION_DEFINITION

    async def invoke(
        self, call: Call, input: ReactivateSubscriptionInput
    ) -> MutationAttempt[SubscriptionSummary]:
        """Reactivate a cancelled subscription before expiration."""
        return await _change_subscription(
            self._client,
            call,
            "reactivateSubscription",
            input.subscription_id,
            "reactivate",
            "reactivated",
            ("active",),
        )


class ListAccountsOperation(_Query):
    """List one bounded page of account identities."""

    _definition = definitions.LIST_ACCOUNTS_DEFINITION

    async def invoke(self, call: Call, input: ListAccountsInput) -> QueryAttempt[AccountPage]:
        """List one bounded page of account identities."""
        return await _list(
            self._client, call, "listAccounts", "/accounts", input.limit, AccountPage(), _account, AccountPage
        )


class SetAccountTimeZoneOperation(_Mutation):
    """Replace an account's preferred IANA time zone."""

    _definition = definitions.SET_ACCOUNT_TIME_ZONE_DEFINITION

    async def invoke(self, call: Call, input: SetAccountTimeZoneInput) -> MutationAttempt[AccountTimeZone]:
        """Replace an account's preferred IANA time zone."""
        name = "setAccountTimeZone"
        empty = AccountTimeZone()
        if not transport._valid_account_id(input.account_id) or not _valid_time_zone(input.time_zone):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        return await _write(
            self._client,
            call,
            name,
            "PUT",
            f"/accounts/{input.account_id}",
            {"preferred_time_zone": input.time_zone},
            empty,
            "updated",
            lambda value: _account_time_zone(value, input.account_id),
            lambda value: value.time_zone == input.time_zone,
        )


class ReactivateAccountOperation(_Mutation):
    """Reactivate an inactive account without restoring deleted billing details."""

    _definition = definitions.REACTIVATE_ACCOUNT_DEFINITION

    async def invoke(self, call: Call, input: ReactivateAccountInput) -> MutationAttempt[AccountLifecycle]:
        """Reactivate an inactive account without restoring deleted billing details."""
        name = "reactivateAccount"
        empty = AccountLifecycle()
        if not transport._valid_account_id(input.account_id):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        path = f"/accounts/{input.account_id}"
        return await _write(
            self._client,
            call,
            name,
            "PUT",
            f"{path}/reactivate",
            None,
            empty,
            "reactivated",
            lambda value: _account_lifecycle(value, input.account_id),
            lambda value: value.state == "active",
            read_back=path,
            reject_other_state=True,
        )


class CreateAccountOperation(_Mutation):
    """Create an account with a call-derived unique code."""

    _definition = definitions.CREATE_ACCOUNT_DEFINITION

    async def invoke(self, call: Call, input: CreateAccountInput) -> MutationAttempt[AccountIdentity]:
        """Create an account with a call-derived unique code."""
        name = "createAccount"
        empty = AccountIdentity()
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,12}", input.code_prefix):
            return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
        code = _derived_code(input.code_prefix, call)
        if code is None:
            return _write_branch(name, "defect", empty, FailureKind.LOCAL_DEFECT)
        return await _write(
            self._client,
            call,
            name,
            "POST",
            "/accounts",
            {"code": code},
            empty,
            "created",
            _account,
            lambda value: value.code == code,
            read_back=f"/accounts/code-{code}",
        )


async def _list(
    client: transport.Client,
    call: Call,
    name: str,
    path: str,
    limit: int,
    empty: Output,
    decode: Callable[[Any], Item],
    page: Callable[[tuple[Item, ...], bool], Output],
) -> QueryAttempt[Output]:
    if type(limit) is not int or not 1 <= limit <= 200:
        return _query_branch(name, "defect", empty, FailureKind.VALIDATION)
    return await _query(
        client, call, name, f"{path}?limit={limit}", empty, "listed", lambda value: _page(value, decode, page)
    )


async def _get(
    client: transport.Client,
    call: Call,
    name: str,
    collection: str,
    identifier: str,
    empty: Output,
    decode: Callable[[Any], Output],
    matches: Callable[[Output], bool],
) -> QueryAttempt[Output]:
    if not transport._valid_account_id(identifier):
        return _query_branch(name, "defect", empty, FailureKind.VALIDATION)

    def decode_matching(value: Any) -> Output:
        result = decode(value)
        if not matches(result):
            raise ValueError("unexpected resource identity")
        return result

    return await _query(
        client, call, name, f"{collection}/{identifier}", empty, "found", decode_matching, has_not_found=True
    )


async def _query(
    client: transport.Client,
    call: Call,
    name: str,
    path: str,
    empty: Output,
    success: str,
    decode: Callable[[Any], Output],
    *,
    has_not_found: bool = False,
) -> QueryAttempt[Output]:
    exchange = await client._send(call, "GET", path)
    status, error = exchange.status, exchange.error
    if error == "credential":
        return _query_branch(name, "defect", empty, FailureKind.AUTHENTICATION)
    if error == "request":
        return QueryAttempt.retry(_failure(name, FailureKind.TRANSPORT))
    if status == 429:
        return QueryAttempt.retry(_failure(name, FailureKind.RATE_LIMIT), exchange.retry_after)
    if status == 408 or status >= 500:
        return QueryAttempt.retry(_failure(name, FailureKind.AVAILABILITY), exchange.retry_after)
    if status == 404 and has_not_found:
        return _query_branch(name, "notFound", empty, FailureKind.NOT_FOUND)
    if status != 200:
        return _query_branch(name, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if error == "too_large":
        return _query_branch(name, "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE)
    if error:
        return QueryAttempt.retry(_failure(name, FailureKind.TRANSPORT))
    try:
        return QueryAttempt.branch_result(success, decode(json.loads(exchange.body)), Receipt())
    except (ValueError, TypeError):
        return _query_branch(name, "invalidResponse", empty, FailureKind.PROTOCOL)


async def _change_subscription(
    client: transport.Client,
    call: Call,
    name: str,
    identifier: str,
    action: str,
    success: str,
    states: tuple[str, ...],
) -> MutationAttempt[SubscriptionSummary]:
    empty = SubscriptionSummary()
    if not transport._valid_account_id(identifier):
        return _write_branch(name, "defect", empty, FailureKind.VALIDATION)
    path = f"/subscriptions/{identifier}"
    return await _write(
        client,
        call,
        name,
        "PUT",
        f"{path}/{action}",
        {},
        empty,
        success,
        _subscription,
        lambda value: value.id == identifier and value.state in states,
        read_back=path,
        reject_other_state=True,
    )


async def _write(
    client: transport.Client,
    call: Call,
    name: str,
    method: str,
    path: str,
    data: dict[str, Any] | None,
    empty: Output,
    success: str,
    decode: Callable[[Any], Output],
    matches: Callable[[Output], bool],
    *,
    read_back: str = "",
    reject_other_state: bool = False,
) -> MutationAttempt[Output]:
    exchange = await client._send(call, method, path, data)
    failure = _request_failure(name, exchange, empty)
    if failure is not None:
        return failure
    refused = _definite_refusal(exchange)
    is_confirmation = bool(read_back) and exchange.status == 422 and refused
    if is_confirmation:
        exchange = await client._send(call, "GET", read_back)
        if exchange.error or exchange.status in (408, 429) or exchange.status >= 500:
            return _write_retry(name, FailureKind.AVAILABILITY, exchange.retry_after)
        if exchange.status != 200:
            return _write_retry(name, FailureKind.AVAILABILITY)
    else:
        accepted = exchange.status == 200 or method == "POST" and exchange.status == 201
        if not accepted:
            if refused:
                return _write_branch(name, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
            return _write_retry(name, FailureKind.TRANSPORT)
        if exchange.error:
            return _write_retry(name, FailureKind.TRANSPORT)
    try:
        result = decode(json.loads(exchange.body))
    except (TypeError, ValueError):
        return _write_retry(name, FailureKind.PROTOCOL)
    if matches(result):
        return MutationAttempt.branch_result(success, result, Receipt())
    if is_confirmation and reject_other_state:
        return _write_branch(name, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    return _write_retry(name, FailureKind.PROTOCOL)


def _request_failure(
    name: str, exchange: transport._Exchange, empty: Output
) -> MutationAttempt[Output] | None:
    if exchange.error == "credential":
        return _write_branch(name, "defect", empty, FailureKind.AUTHENTICATION)
    if exchange.error == "request":
        return _write_retry(name, FailureKind.TRANSPORT)
    if exchange.status == 429:
        return _write_retry(name, FailureKind.RATE_LIMIT, exchange.retry_after)
    if exchange.status == 408 or exchange.status >= 500:
        return _write_retry(name, FailureKind.AVAILABILITY, exchange.retry_after)
    return None


def _definite_refusal(exchange: transport._Exchange) -> bool:
    if exchange.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        error = _record(_record(json.loads(exchange.body)).get("error"))
        return bool(_text(error, "type").strip() and _text(error, "message").strip())
    except (TypeError, ValueError):
        return False


def _page(
    value: Any, decode: Callable[[Any], Item], page: Callable[[tuple[Item, ...], bool], Output]
) -> Output:
    document = _record(value)
    entries = document.get("data")
    more = document.get("has_more")
    if more is None:
        more = False
    if document.get("object") != "list" or not isinstance(entries, list) or type(more) is not bool:
        raise ValueError("invalid Recurly list")
    return page(tuple(decode(item) for item in entries), more)


def _invoice(value: Any) -> InvoiceSummary:
    item = _record(value)
    return InvoiceSummary(_identifier(item), _required_text(item, "state"))


def _subscription(value: Any) -> SubscriptionSummary:
    item = _record(value)
    return SubscriptionSummary(_identifier(item), _required_text(item, "state"))


def _plan(value: Any) -> PlanSummary:
    item = _record(value)
    return PlanSummary(_identifier(item), _required_text(item, "code"), _required_text(item, "name"))


def _plan_matches(value: PlanSummary, identifier: str) -> bool:
    return value.code == identifier[5:] if identifier.startswith("code-") else value.id == identifier


def _account(value: Any) -> AccountIdentity:
    item = _record(value)
    return AccountIdentity(_identifier(item), _identifier(item, "code"))


def _account_matching(value: Any, identifier: str) -> tuple[AccountIdentity, dict[str, Any]]:
    item = _record(value)
    account = _account(item)
    matches = account.code == identifier[5:] if identifier.startswith("code-") else account.id == identifier
    if not matches:
        raise ValueError("account identity does not match request")
    return account, item


def _account_time_zone(value: Any, identifier: str) -> AccountTimeZone:
    account, item = _account_matching(value, identifier)
    return AccountTimeZone(account.id, account.code, _required_text(item, "preferred_time_zone"))


def _account_lifecycle(value: Any, identifier: str) -> AccountLifecycle:
    account, item = _account_matching(value, identifier)
    return AccountLifecycle(account.id, account.code, _required_text(item, "state"))


def _record(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected a Recurly object")
    return value


def _identifier(value: dict[str, Any], field: str = "id") -> str:
    identifier = _text(value, field)
    if not transport._valid_account_id(identifier):
        raise ValueError("invalid resource ID")
    return identifier


def _required_text(value: dict[str, Any], field: str) -> str:
    text = _text(value, field)
    if not text:
        raise ValueError("required text missing")
    return text


def _text(value: dict[str, Any], field: str) -> str:
    text = value.get(field)
    if text is None:
        return ""
    if not isinstance(text, str):
        raise ValueError("invalid text")
    return text


def _derived_code(prefix: str, call: Call) -> str | None:
    code = prefix + "_" + str(call.idempotency_key or "").replace("-", "")
    return code if 34 <= len(code.encode()) <= 50 else None


def _valid_name(value: str) -> bool:
    return bool(value.strip()) and len(value.encode()) <= 255


def _valid_time_zone(value: str) -> bool:
    if not value or ".." in value:
        return False
    if value in ("Local", "UTC"):
        return True
    try:
        ZoneInfo(value)
    except (ValueError, ZoneInfoNotFoundError):
        return False
    return True


def _failure(name: str, kind: FailureKind) -> Failure:
    return Failure(kind, "recurly", name, f"Recurly {name} failed with {kind.value}")


def _query_branch(name: str, branch: str, empty: Output, kind: FailureKind) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(name, kind))


def _write_branch(name: str, branch: str, empty: Output, kind: FailureKind) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(name, kind))


def _write_retry(name: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(name, kind), delay)
