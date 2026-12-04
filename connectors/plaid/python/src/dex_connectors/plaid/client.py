# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Plaid accounts reads with Go-compatible outcomes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_ACCOUNTS_DEFINITION, GET_ITEM_DEFINITION, REMOVE_ITEM_DEFINITION
from .models import (
    AccountsSnapshot,
    AccountSummary,
    GetAccountsInput,
    GetItemInput,
    ItemRemoval,
    ItemSummary,
    RemoveItemInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _retryable_failure(exchange: _Exchange, operation: str) -> tuple[Failure, float] | None:
    if exchange.error == "request":
        return Failure(FailureKind.TRANSPORT, "plaid", operation, "Plaid request failed"), 0
    if exchange.status == 429:
        return Failure(
            FailureKind.RATE_LIMIT, "plaid", operation, "Plaid rate limited the request"
        ), exchange.retry_after
    if exchange.status == 408 or exchange.status >= 500:
        return Failure(
            FailureKind.AVAILABILITY, "plaid", operation, "Plaid is temporarily unavailable"
        ), exchange.retry_after
    return None


def _query_error(exchange: _Exchange, operation: str) -> tuple[str, Failure] | None:
    if exchange.error == "credential":
        return "defect", Failure(
            FailureKind.AUTHENTICATION, "plaid", operation, "Plaid credentials are unavailable or invalid"
        )
    if exchange.status == 404 or (
        not exchange.error and _fields_item_not_found(_response_fields(exchange.body))
    ):
        return "notFound", Failure(FailureKind.NOT_FOUND, "plaid", operation, "Plaid did not expose the Item")
    if exchange.status != 200:
        return "providerRejected", Failure(
            FailureKind.PROVIDER_REJECTION, "plaid", operation, f"Plaid rejected HTTP {exchange.status}"
        )
    if exchange.error == "too_large":
        return "invalidResponse", Failure(
            FailureKind.RESPONSE_TOO_LARGE, "plaid", operation, "Plaid response exceeded the configured limit"
        )
    return None


def _valid_item_id(item_id: object) -> bool:
    return (
        isinstance(item_id, str)
        and 1 <= len(item_id) <= 128
        and all(
            character in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
            for character in item_id
        )
    )


def _reject_nonfinite_number(value: str) -> None:
    raise ValueError("non-finite number in Plaid JSON")


def _plaid_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    fields: dict[str, Any] = {}
    invalid: set[str] = set()
    for name, value in pairs:
        key = name.lower()
        if key in ("error_type", "error_code"):
            if value is None:
                continue
            if not isinstance(value, str):
                invalid.add(key)
        elif key == "removed" and value is not None and not isinstance(value, bool):
            invalid.add(key)
        fields[key] = value
    for key in invalid:
        fields.pop(key, None)
    return fields


def _response_fields(body: bytes) -> dict[str, Any]:
    try:
        fields = json.loads(
            body.decode("utf-8", errors="replace"),
            parse_constant=_reject_nonfinite_number,
            object_pairs_hook=_plaid_object,
        )
    except ValueError:
        return {}
    return fields if isinstance(fields, dict) else {}


def _fields_item_not_found(fields: dict[str, Any]) -> bool:
    return fields.get("error_type") == "ITEM_ERROR" and fields.get("error_code") == "ITEM_NOT_FOUND"


def _decode_accounts(body: bytes, requested_item_id: str) -> AccountsSnapshot:
    raw: Any = json.loads(body, parse_constant=_reject_nonfinite_number)
    if (
        not isinstance(raw, dict)
        or not isinstance(raw.get("item"), dict)
        or raw["item"].get("item_id") != requested_item_id
        or not isinstance(raw.get("accounts"), list)
    ):
        raise ValueError("Item identity or accounts missing")
    accounts: list[AccountSummary] = []
    for account in raw["accounts"]:
        if (
            not isinstance(account, dict)
            or not isinstance(account.get("account_id"), str)
            or not account["account_id"].strip()
            or not isinstance(account.get("type"), str)
            or not account["type"].strip()
        ):
            raise ValueError("account identity or type missing")
        subtype = account.get("subtype")
        if subtype is not None and not isinstance(subtype, str):
            raise ValueError("account subtype is invalid")
        accounts.append(AccountSummary(account["account_id"], account["type"], subtype or ""))
    return AccountsSnapshot(requested_item_id, tuple(accounts))


class Client:
    """Resolve Item credentials per call and read account routing fields."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Plaid configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Plaid request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_accounts(self) -> GetAccountsOperation:
        """Bind the getAccounts Query to this client."""
        return GetAccountsOperation(self)

    def get_item(self) -> GetItemOperation:
        """Read the Item bound to this connection."""
        return GetItemOperation(self)

    def remove_item(self) -> RemoveItemOperation:
        """Disconnect the Item bound to this connection."""
        return RemoveItemOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _post_item(self, call: Call, path: str) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            client_id = credential.client_id.reveal()
            secret = credential.secret.reveal()
            access_token = credential.access_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if (
            not is_header_safe_credential(client_id)
            or not is_header_safe_credential(secret)
            or not access_token
        ):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                "POST",
                self.base_url + path,
                headers={"Accept": "application/json", "PLAID-CLIENT-ID": client_id, "PLAID-SECRET": secret},
                json={"access_token": access_token},
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetAccountsOperation:
    """Read account IDs, types, and subtypes for one linked Item."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated account Query."""
        return GET_ACCOUNTS_DEFINITION

    async def invoke(self, call: Call, input: GetAccountsInput) -> QueryAttempt[AccountsSnapshot]:
        """Classify Item account lookup outcomes consistently with Go."""
        if not isinstance(input, GetAccountsInput) or not _valid_item_id(input.item_id):
            failure = Failure(
                FailureKind.VALIDATION, "plaid", "getAccounts", "Item ID must be 1–128 URL-safe characters"
            )
            return QueryAttempt.branch_result("defect", AccountsSnapshot(), Receipt(), failure)
        exchange = await self.client._post_item(call, "/accounts/get")
        retry = _retryable_failure(exchange, "getAccounts")
        if retry:
            return QueryAttempt.retry(*retry)
        error = _query_error(exchange, "getAccounts")
        if error:
            branch, failure = error
            return QueryAttempt.branch_result(branch, AccountsSnapshot(), Receipt(), failure)
        if exchange.error:
            return QueryAttempt.retry(
                Failure(FailureKind.TRANSPORT, "plaid", "getAccounts", "Plaid response was interrupted")
            )
        try:
            accounts_status = _decode_accounts(exchange.body, input.item_id)
        except (ValueError, TypeError, UnicodeDecodeError):
            failure = Failure(
                FailureKind.PROTOCOL, "plaid", "getAccounts", "Plaid returned invalid accounts JSON"
            )
            return QueryAttempt.branch_result("invalidResponse", AccountsSnapshot(), Receipt(), failure)
        return QueryAttempt.branch_result("found", accounts_status, Receipt())


class GetItemOperation:
    """Read the identity and enabled products for one linked Item."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Item Query contract."""
        return GET_ITEM_DEFINITION

    async def invoke(self, call: Call, input: GetItemInput) -> QueryAttempt[ItemSummary]:
        """Read the connection's Item without returning credentials or account details."""
        exchange = await self.client._post_item(call, "/item/get")
        retry = _retryable_failure(exchange, "getItem")
        if retry:
            return QueryAttempt.retry(*retry)
        error = _query_error(exchange, "getItem")
        if error:
            branch, failure = error
            return QueryAttempt.branch_result(branch, ItemSummary(), Receipt(), failure)
        if exchange.error:
            return QueryAttempt.retry(
                Failure(FailureKind.TRANSPORT, "plaid", "getItem", "Plaid response was interrupted")
            )
        item = _response_fields(exchange.body).get("item")
        if isinstance(item, dict):
            item_id = item.get("item_id")
            institution = item.get("institution_id")
            products = item.get("products")
            if (
                isinstance(item_id, str)
                and _valid_item_id(item_id)
                and (institution is None or isinstance(institution, str))
                and isinstance(products, list)
                and all(isinstance(p, str) and p for p in products)
            ):
                return QueryAttempt.branch_result(
                    "found", ItemSummary(item_id, institution or "", tuple(products)), Receipt()
                )
        failure = Failure(FailureKind.PROTOCOL, "plaid", "getItem", "Plaid returned invalid Item JSON")
        return QueryAttempt.branch_result("invalidResponse", ItemSummary(), Receipt(), failure)


class RemoveItemOperation:
    """Disconnect the Item whose access token is stored in this connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Item removal contract."""
        return REMOVE_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: RemoveItemInput) -> IdempotencyKey:
        """Correlate repeated removals with the same Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: RemoveItemInput) -> MutationAttempt[ItemRemoval]:
        """Confirm removal or a previously absent Item. Retry incomplete confirmations."""
        exchange = await self.client._post_item(call, "/item/remove")
        retry = _retryable_failure(exchange, "removeItem")
        if retry:
            return MutationAttempt.retry(*retry)
        if exchange.error == "credential":
            failure = Failure(
                FailureKind.AUTHENTICATION,
                "plaid",
                "removeItem",
                "Plaid credentials are unavailable or invalid",
            )
            return MutationAttempt.branch_result("defect", ItemRemoval(), Receipt(), failure)
        fields = _response_fields(exchange.body)
        if not exchange.error and _fields_item_not_found(fields):
            return MutationAttempt.branch_result("removed", ItemRemoval(True), Receipt())
        if exchange.status != 200:
            if exchange.status in (400, 401, 403, 404, 411, 413, 414, 415, 422) and all(
                isinstance(fields.get(key), str) and fields[key] for key in ("error_type", "error_code")
            ):
                failure = Failure(
                    FailureKind.PROVIDER_REJECTION,
                    "plaid",
                    "removeItem",
                    f"Plaid rejected HTTP {exchange.status}",
                )
                return MutationAttempt.branch_result("providerRejected", ItemRemoval(), Receipt(), failure)
            return MutationAttempt.retry(
                Failure(FailureKind.TRANSPORT, "plaid", "removeItem", "Plaid Item removal outcome is unknown")
            )
        if exchange.error:
            return MutationAttempt.retry(
                Failure(FailureKind.TRANSPORT, "plaid", "removeItem", "Plaid response was interrupted")
            )
        if fields.get("removed") is not True:
            return MutationAttempt.retry(
                Failure(
                    FailureKind.PROTOCOL,
                    "plaid",
                    "removeItem",
                    "Plaid Item removal confirmation is incomplete",
                )
            )
        return MutationAttempt.branch_result("removed", ItemRemoval(True), Receipt())
