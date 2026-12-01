# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Dataverse account queries and repeat-safe mutations."""

from __future__ import annotations

import hashlib
import json
from typing import TypeVar
from urllib.parse import urlencode
from uuid import UUID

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
from dex_connectors.sdk.providerhttp import read_error_tokens

from ._generated import definitions as defs
from .client import _UUID, Client, _Exchange
from .models import (
    Account,
    AccountDeletion,
    Accounts,
    CreateAccountInput,
    DeleteAccountInput,
    GetAccountInput,
    ListAccountsInput,
    UpdateAccountInput,
)

_Output = TypeVar("_Output")
_ACCOUNTS = "/api/data/v9.2/accounts"
_SELECT_ACCOUNT = "?$select=accountid,name"
_ID_PREFIX = "microsoft-dynamics-365-sales/account/"
_NAME_WHITESPACE = (
    "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


class ListAccountsOperation:
    """Read one bounded set of accounts ordered by ID."""

    def __init__(self, client: Client) -> None:
        """Bind a Dataverse client."""
        if client is None:
            raise TypeError("Dataverse client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated list contract."""
        return defs.LIST_ACCOUNTS_DEFINITION

    async def invoke(self, call: Call, input: ListAccountsInput) -> QueryAttempt[Accounts]:
        """Validate the limit before querying Dataverse."""
        operation = "listAccounts"
        empty = Accounts()
        if not 1 <= input.top <= 100:
            return _query_branch(
                operation, defs.DEFECT, empty, FailureKind.VALIDATION, "account result limit is invalid"
            )
        query = urlencode({"$orderby": "accountid asc", "$select": "accountid,name", "$top": input.top})
        response = await self.client._request_dataverse(call, "GET", _ACCOUNTS + "?" + query)
        failed = _query_failure(operation, response, empty)
        if failed is not None:
            return failed
        if response.error:
            return _query_branch(
                operation,
                defs.INVALID_RESPONSE,
                empty,
                FailureKind.RESPONSE_TOO_LARGE,
                "Microsoft account list was unreadable",
            )
        try:
            document = json.loads(response.body)
            rows = document.get("value") if isinstance(document, dict) else None
            if not isinstance(rows, list) or len(rows) > input.top:
                raise ValueError("invalid account collection")
            result = Accounts(tuple(_account(row) for row in rows))
        except (ValueError, UnicodeError):
            return _query_branch(
                operation,
                defs.INVALID_RESPONSE,
                empty,
                FailureKind.PROTOCOL,
                "Dataverse returned invalid accounts JSON",
            )
        return QueryAttempt.branch_result(defs.LISTED, result, Receipt())


class GetAccountOperation:
    """Read one account by Dataverse UUID."""

    def __init__(self, client: Client) -> None:
        """Bind a Dataverse client."""
        if client is None:
            raise TypeError("Dataverse client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated lookup contract."""
        return defs.GET_ACCOUNT_DEFINITION

    async def invoke(self, call: Call, input: GetAccountInput) -> QueryAttempt[Account]:
        """Request and verify one account identity."""
        operation = "getAccount"
        empty = Account()
        if not _UUID.fullmatch(input.account_id):
            return _query_branch(
                operation, defs.DEFECT, empty, FailureKind.VALIDATION, "account ID is invalid"
            )
        response = await self.client._request_dataverse(
            call, "GET", _path(input.account_id) + _SELECT_ACCOUNT
        )
        if response.status == 404 and not response.is_token_response and _retry_kind(response) is None:
            return QueryAttempt.branch_result(defs.MISSING, empty, Receipt())
        failed = _query_failure(operation, response, empty)
        if failed is not None:
            return failed
        account = _matching_account(response, input.account_id)
        if account is None:
            return _query_branch(
                operation,
                defs.INVALID_RESPONSE,
                empty,
                FailureKind.PROTOCOL,
                "Dataverse returned invalid account JSON",
            )
        return QueryAttempt.branch_result(defs.FOUND, account, Receipt())


class CreateAccountOperation:
    """Create one account using a UUID derived from the stable call ID."""

    def __init__(self, client: Client) -> None:
        """Bind a Dataverse client."""
        if client is None:
            raise TypeError("Dataverse client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated create contract."""
        return defs.CREATE_ACCOUNT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: CreateAccountInput) -> IdempotencyKey:
        """Preserve the same identity on each attempt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateAccountInput) -> MutationAttempt[Account]:
        """Create conditionally and confirm an existing record after a retry."""
        operation = "createAccount"
        empty = Account()
        if not _valid_name(input.name):
            return _mutation_branch(
                operation, defs.DEFECT, empty, FailureKind.VALIDATION, "account name is invalid"
            )
        identifier = str(
            UUID(bytes=hashlib.sha1((_ID_PREFIX + str(call.id)).encode()).digest()[:16], version=5)
        )
        account = Account(identifier, input.name.strip(_NAME_WHITESPACE))
        response = await self.client._request_dataverse(
            call,
            "PATCH",
            _path(identifier),
            body=_name_body(account.name),
            condition={"Content-Type": "application/json", "If-None-Match": "*"},
        )
        failed = _mutation_failure(operation, response, empty)
        if failed is not None:
            return failed
        if response.error == "invalid_token":
            return _mutation_branch(
                operation, defs.INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "Microsoft token was invalid"
            )
        if response.error:
            return _mutation_retry(
                operation, FailureKind.PROTOCOL, "Microsoft account response is unreadable"
            )
        if response.status == 412 and not response.is_token_response:
            existing = await self.client._request_dataverse(call, "GET", _path(identifier) + _SELECT_ACCOUNT)
            if kind := _retry_kind(existing):
                return _mutation_retry(
                    operation,
                    kind,
                    "Microsoft account confirmation is temporarily unavailable",
                    existing.retry_after,
                )
            matched = _matching_account(existing, identifier)
            if matched is not None and matched.name == account.name:
                return MutationAttempt.branch_result(defs.CREATED, account, Receipt())
            return _mutation_retry(
                operation, FailureKind.CONFLICT, "Dataverse account creation remains unconfirmed"
            )
        if not response.is_token_response and response.status in (201, 204):
            return MutationAttempt.branch_result(defs.CREATED, account, Receipt())
        return _refusal(operation, response, empty)


class UpdateAccountOperation:
    """Replace the name on an existing Dataverse account."""

    def __init__(self, client: Client) -> None:
        """Bind a Dataverse client."""
        if client is None:
            raise TypeError("Dataverse client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated update contract."""
        return defs.UPDATE_ACCOUNT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: UpdateAccountInput) -> IdempotencyKey:
        """Use the stable call identity for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpdateAccountInput) -> MutationAttempt[Account]:
        """Set the account name without creating a missing account."""
        operation = "updateAccount"
        empty = Account()
        if not _UUID.fullmatch(input.account_id) or not _valid_name(input.name):
            return _mutation_branch(
                operation, defs.DEFECT, empty, FailureKind.VALIDATION, "account ID or name is invalid"
            )
        account = Account(input.account_id, input.name.strip(_NAME_WHITESPACE))
        response = await self.client._request_dataverse(
            call,
            "PATCH",
            _path(input.account_id),
            body=_name_body(account.name),
            condition={"Content-Type": "application/json", "If-Match": "*"},
        )
        failed = _mutation_failure(operation, response, empty)
        if failed is not None:
            return failed
        if response.status == 404 and _definite_refusal(response):
            return MutationAttempt.branch_result(defs.MISSING, empty, Receipt())
        if response.status != 204 or response.is_token_response:
            return _refusal(operation, response, empty)
        if response.error:
            return _mutation_retry(
                operation, FailureKind.PROTOCOL, "Microsoft account update response is unreadable"
            )
        return MutationAttempt.branch_result(defs.UPDATED, account, Receipt())


class DeleteAccountOperation:
    """Delete an account by UUID and accept an already absent record."""

    def __init__(self, client: Client) -> None:
        """Bind a Dataverse client."""
        if client is None:
            raise TypeError("Dataverse client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated delete contract."""
        return defs.DELETE_ACCOUNT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: DeleteAccountInput) -> IdempotencyKey:
        """Use the stable call identity for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteAccountInput) -> MutationAttempt[AccountDeletion]:
        """Confirm the account is absent after a Dataverse response."""
        operation = "deleteAccount"
        empty = AccountDeletion()
        if not _UUID.fullmatch(input.account_id):
            return _mutation_branch(
                operation, defs.DEFECT, empty, FailureKind.VALIDATION, "account ID is invalid"
            )
        response = await self.client._request_dataverse(call, "DELETE", _path(input.account_id))
        failed = _mutation_failure(operation, response, empty)
        if failed is not None:
            return failed
        if response.error:
            return _mutation_retry(
                operation, FailureKind.PROTOCOL, "Microsoft account deletion response is unreadable"
            )
        if not response.is_token_response and response.status in (204, 404):
            return MutationAttempt.branch_result(defs.DELETED, AccountDeletion(True), Receipt())
        return _refusal(operation, response, empty)


def _path(account_id: str) -> str:
    return f"{_ACCOUNTS}({account_id})"


def _name_body(name: str) -> str:
    return json.dumps({"name": name}, ensure_ascii=False, separators=(",", ":"))


def _valid_name(name: str) -> bool:
    try:
        return (
            bool(name.strip(_NAME_WHITESPACE))
            and len(name.encode()) <= 160
            and not any(c in name for c in "\x00\r\n")
        )
    except UnicodeError:
        return False


def _account(value: object) -> Account:
    if not isinstance(value, dict):
        raise ValueError("account must be an object")
    identifier = value.get("accountid")
    name = value.get("name")
    if (
        not isinstance(identifier, str)
        or not _UUID.fullmatch(identifier)
        or not isinstance(name, str)
        or not _valid_name(name)
    ):
        raise ValueError("invalid account identity")
    return Account(identifier, name)


def _matching_account(response: _Exchange, account_id: str) -> Account | None:
    if response.status != 200 or response.error:
        return None
    try:
        account = _account(json.loads(response.body))
    except (ValueError, UnicodeError):
        return None
    return account if account.account_id.lower() == account_id.lower() else None


def _retry_kind(response: _Exchange) -> FailureKind | None:
    if response.error == "request":
        return FailureKind.TRANSPORT
    if response.status == 429:
        return FailureKind.RATE_LIMIT
    if response.status == 408 or response.status >= 500:
        return FailureKind.AVAILABILITY
    if response.error == "interrupted":
        return FailureKind.TRANSPORT
    return None


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "microsoft-dynamics-365-sales", operation, message)


def _query_branch(
    operation: str, branch: str, value: _Output, kind: FailureKind, message: str
) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _query_failure(operation: str, response: _Exchange, empty: _Output) -> QueryAttempt[_Output] | None:
    if kind := _retry_kind(response):
        return QueryAttempt.retry(
            _failure(operation, kind, "Microsoft account read is temporarily unavailable"),
            response.retry_after,
        )
    if response.error == "credential":
        return _query_branch(
            operation, defs.DEFECT, empty, FailureKind.AUTHENTICATION, "client credentials are unavailable"
        )
    if response.status != 200:
        return _query_branch(
            operation,
            defs.PROVIDER_REJECTED,
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Microsoft rejected HTTP {response.status}",
        )
    return None


def _mutation_branch(
    operation: str, branch: str, value: _Output, kind: FailureKind, message: str
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[_Output]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _mutation_failure(operation: str, response: _Exchange, empty: _Output) -> MutationAttempt[_Output] | None:
    if kind := _retry_kind(response):
        return _mutation_retry(
            operation, kind, "Microsoft account write is temporarily unavailable", response.retry_after
        )
    if response.error == "credential":
        return _mutation_branch(
            operation, defs.DEFECT, empty, FailureKind.AUTHENTICATION, "client credentials are unavailable"
        )
    return None


def _definite_refusal(response: _Exchange) -> bool:
    return (
        not response.error
        and not response.is_token_response
        and response.status in (400, 401, 403, 404, 411, 413, 414, 415, 422)
        and bool(read_error_tokens(response.body, ("/error/code",)))
    )


def _refusal(operation: str, response: _Exchange, empty: _Output) -> MutationAttempt[_Output]:
    kind = FailureKind.PROVIDER_REJECTION
    if _definite_refusal(response):
        return _mutation_branch(
            operation, defs.PROVIDER_REJECTED, empty, kind, f"Microsoft rejected HTTP {response.status}"
        )
    return _mutation_retry(operation, kind, "Microsoft account write outcome is unknown")
