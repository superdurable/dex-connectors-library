# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated Drip reads with Go-compatible decisions."""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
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

from . import operations
from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_SUBSCRIBER_DEFINITION, LIST_ACCOUNTS_DEFINITION
from .models import AccountMetadata, AccountsList, GetSubscriberInput, ListAccountsInput, SubscriberMetadata

Output = TypeVar("Output")
USER_AGENT = "Dex Connector (https://superdurable.io)"


@dataclass(frozen=True, slots=True)
class _Outcome:
    """One classified provider failure or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply a provider decision to the operation's empty output."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


def _failure(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "drip", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _failure(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Drip returned invalid JSON"
    ).with_empty(empty)


@dataclass(frozen=True, slots=True)
class _Exchange:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


class Client:
    """Resolve the Drip API token per call and bound provider responses."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Drip configuration and credential source are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Drip response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Drip timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_accounts(self) -> ListAccountsOperation:
        """Bind the account discovery Query."""
        return ListAccountsOperation(self)

    def get_subscriber(self) -> GetSubscriberOperation:
        """Bind the subscriber metadata Query."""
        return GetSubscriberOperation(self)

    def list_campaigns(self) -> operations.ListCampaignsOperation:
        """Bind the list campaigns operation."""
        return operations.ListCampaignsOperation(self)

    def get_campaign(self) -> operations.GetCampaignOperation:
        """Bind the get campaign operation."""
        return operations.GetCampaignOperation(self)

    def activate_campaign(self) -> operations.ActivateCampaignOperation:
        """Bind the activate campaign operation."""
        return operations.ActivateCampaignOperation(self)

    def pause_campaign(self) -> operations.PauseCampaignOperation:
        """Bind the pause campaign operation."""
        return operations.PauseCampaignOperation(self)

    def list_campaign_subscribers(self) -> operations.ListCampaignSubscribersOperation:
        """Bind the list campaign subscribers operation."""
        return operations.ListCampaignSubscribersOperation(self)

    def list_subscriber_campaign_subscriptions(
        self,
    ) -> operations.ListSubscriberCampaignSubscriptionsOperation:
        """Bind the list subscriber campaign subscriptions operation."""
        return operations.ListSubscriberCampaignSubscriptionsOperation(self)

    def subscribe_to_campaign(self) -> operations.SubscribeToCampaignOperation:
        """Bind the subscribe to campaign operation."""
        return operations.SubscribeToCampaignOperation(self)

    def remove_subscriber_from_campaign(self) -> operations.RemoveSubscriberFromCampaignOperation:
        """Bind the remove subscriber from campaign operation."""
        return operations.RemoveSubscriberFromCampaignOperation(self)

    def unsubscribe_subscriber_from_all(self) -> operations.UnsubscribeSubscriberFromAllOperation:
        """Bind the unsubscribe subscriber from all operation."""
        return operations.UnsubscribeSubscriberFromAllOperation(self)

    def list_subscribers(self) -> operations.ListSubscribersOperation:
        """Bind the list subscribers operation."""
        return operations.ListSubscribersOperation(self)

    def upsert_subscriber(self) -> operations.UpsertSubscriberOperation:
        """Bind the upsert subscriber operation."""
        return operations.UpsertSubscriberOperation(self)

    def delete_subscriber(self) -> operations.DeleteSubscriberOperation:
        """Bind the delete subscriber operation."""
        return operations.DeleteSubscriberOperation(self)

    async def aclose(self) -> None:
        """Close the transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str, has_not_found: bool) -> Any:
        """Fetch JSON or classify a provider failure without retaining its body."""
        response = await self._send(call, "GET", path)
        status, delay, error = response.status, response.retry_after, response.error
        if error == "credential":
            return _failure(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        if error == "request":
            return _Outcome(
                "", Failure(FailureKind.TRANSPORT, "drip", operation, "Drip request failed"), True
            )
        if status == 429:
            return _Outcome(
                "",
                Failure(FailureKind.RATE_LIMIT, "drip", operation, "Drip rate limited the request"),
                True,
                delay,
            )
        if status == 408 or status >= 500:
            return _Outcome(
                "",
                Failure(FailureKind.AVAILABILITY, "drip", operation, "Drip is temporarily unavailable"),
                True,
                delay,
            )
        if status == 404 and has_not_found:
            return _failure(operation, "notFound", FailureKind.NOT_FOUND, "Drip did not find the resource")
        if status != 200:
            return _failure(
                operation, "providerRejected", FailureKind.PROVIDER_REJECTION, f"Drip rejected HTTP {status}"
            )
        if error == "too_large":
            return _failure(
                operation,
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Drip response exceeded the configured limit",
            )
        if error:
            return _Outcome(
                "", Failure(FailureKind.TRANSPORT, "drip", operation, "Drip response was interrupted"), True
            )
        try:
            return json.loads(response.body)
        except (ValueError, UnicodeDecodeError):
            return _failure(operation, "invalidResponse", FailureKind.PROTOCOL, "Drip returned invalid JSON")

    async def _send(
        self, call: Call, method: str, path: str, data: dict[str, Any] | None = None
    ) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
            if not is_header_safe_credential(api_key):
                raise ValueError("invalid API token")
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        basic = base64.b64encode((api_key + ":").encode("utf-8")).decode("ascii")
        headers = {"Accept": "application/json", "Authorization": "Basic " + basic, "User-Agent": USER_AGENT}
        if data is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(method, self.base_url + path, headers=headers, json=data)
            response, _ = await send_traced(self.http_client, request)
        except (httpx.HTTPError, ValueError, ProviderTransportError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(response.status_code, body, retry_after)
        finally:
            await response.aclose()


class ListAccountsOperation:
    """List Drip account IDs and names without private fields."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_ACCOUNTS_DEFINITION

    async def invoke(self, call: Call, input: ListAccountsInput) -> QueryAttempt[AccountsList]:
        """Read accessible accounts or select a Go-compatible optional branch."""
        empty = AccountsList()
        if not isinstance(input, ListAccountsInput):
            return _failure(
                "listAccounts", "defect", FailureKind.VALIDATION, "account list input is invalid"
            ).with_empty(empty)
        response = await self.client.get(call, "listAccounts", "/accounts", False)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        records = response.get("accounts") if isinstance(response, dict) else None
        if not isinstance(records, list):
            return _invalid("listAccounts", empty)
        accounts = []
        for item in records:
            if (
                not isinstance(item, dict)
                or not isinstance(item.get("id"), str)
                or not item["id"]
                or not isinstance(item.get("name"), str)
                or not item["name"]
            ):
                return _invalid("listAccounts", empty)
            accounts.append(AccountMetadata(item["id"], item["name"]))
        return QueryAttempt.branch_result("listed", AccountsList(tuple(accounts)), Receipt())


class GetSubscriberOperation:
    """Read one subscriber's identity and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_SUBSCRIBER_DEFINITION

    async def invoke(self, call: Call, input: GetSubscriberInput) -> QueryAttempt[SubscriberMetadata]:
        """Read a subscriber after validating account and subscriber identifiers."""
        empty = SubscriberMetadata()
        if not isinstance(input, GetSubscriberInput) or not _valid_subscriber_input(input):
            return _failure(
                "getSubscriber",
                "defect",
                FailureKind.VALIDATION,
                "account ID or subscriber identifier is invalid",
            ).with_empty(empty)
        path = operations._subscriber_path(input.account_id, input.subscriber_id_or_email)
        response = await self.client.get(call, "getSubscriber", path, True)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        try:
            subscriber = operations._single_subscriber(response)
        except (TypeError, ValueError):
            return _invalid("getSubscriber", empty)
        return QueryAttempt.branch_result("found", subscriber, Receipt())


def _valid_subscriber_input(input: GetSubscriberInput) -> bool:
    return operations._valid_id(input.account_id) and operations._valid_subscriber(
        input.subscriber_id_or_email
    )
