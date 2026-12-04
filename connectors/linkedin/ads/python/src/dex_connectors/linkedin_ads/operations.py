# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded LinkedIn Ads reads and provider outcome decisions."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from typing import Any, Never, Protocol, TypeVar
from urllib.parse import urlencode

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from ._generated import definitions
from .client import Client, Exchange
from .models import (
    AdAccount,
    AdAccountsPage,
    Campaign,
    CampaignGroup,
    CampaignGroupsPage,
    CampaignsPage,
    Creative,
    CreativesPage,
    GetAdAccountInput,
    GetCampaignGroupInput,
    GetCampaignInput,
    GetCreativeInput,
    ListAdAccountsInput,
    ListCampaignGroupsInput,
    ListCampaignsInput,
    ListCreativesInput,
)

_Output = TypeVar("_Output")


def _branch(
    operation: str, empty: _Output, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[_Output]:
    failure = Failure(kind, "linkedin-ads", operation, message)
    return QueryAttempt.branch_result(branch, empty, Receipt(), failure)


def _retry(operation: str, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, "linkedin-ads", operation, message), delay)


def _document(body: bytes) -> dict[str, Any] | None:
    try:
        value: Any = json.loads(body, parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _reject_constant(value: str) -> Never:
    raise ValueError("invalid JSON number")


def _safe_page_token(token: str) -> bool:
    return len(token) <= 1024 and all(33 <= ord(character) <= 126 for character in token)


def _read_failure(
    operation: str, empty: _Output, exchange: Exchange, *, lookup: bool = False
) -> QueryAttempt[_Output] | None:
    if exchange.error == "credential":
        return _branch(
            operation,
            empty,
            "defect",
            FailureKind.AUTHENTICATION,
            "connection credentials are unavailable or invalid",
        )
    if exchange.error in ("request", "refresh"):
        return _retry(operation, FailureKind.TRANSPORT, "LinkedIn Ads request failed")
    if exchange.status == 429:
        return _retry(
            operation, FailureKind.RATE_LIMIT, "LinkedIn Ads rate limited the request", exchange.retry_after
        )
    if exchange.status == 408 or exchange.status >= 500:
        return _retry(
            operation,
            FailureKind.AVAILABILITY,
            "LinkedIn Ads is temporarily unavailable",
            exchange.retry_after,
        )
    if lookup and exchange.status == 404:
        return _branch(
            operation, empty, "notFound", FailureKind.NOT_FOUND, "LinkedIn Ads did not find the resource"
        )
    if lookup and exchange.status != 200:
        return _branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"LinkedIn Ads rejected HTTP {exchange.status}",
        )
    if exchange.error == "too_large":
        return _branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "LinkedIn Ads response exceeded the configured limit",
        )
    if exchange.error:
        return _retry(operation, FailureKind.TRANSPORT, "LinkedIn Ads response was interrupted")
    if exchange.status != 200:
        return _branch(
            operation,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"LinkedIn Ads rejected HTTP {exchange.status}",
        )
    return None


class ListAdAccountsOperation:
    """Read one cursor-based page of LinkedIn ad account identities."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated ad account Query contract."""
        return definitions.LIST_AD_ACCOUNTS_DEFINITION

    async def invoke(self, call: Call, input: ListAdAccountsInput) -> QueryAttempt[AdAccountsPage]:
        """Fetch and validate one bounded ad account page."""
        operation = "listAdAccounts"
        empty = AdAccountsPage()
        if input.page_size < 0 or input.page_size > 1000 or not _safe_page_token(input.page_token):
            return _branch(
                operation, empty, "defect", FailureKind.VALIDATION, "account page size or cursor is invalid"
            )
        page_size = input.page_size or 100
        query = {"q": "search", "pageSize": str(page_size)}
        if input.page_token:
            query["pageToken"] = input.page_token
        exchange = await self.client.get(call, "/rest/adAccounts?" + urlencode(sorted(query.items())))
        failure = _read_failure(operation, empty, exchange)
        if failure is not None:
            return failure
        document = _document(exchange.body)
        if document is None:
            return _branch(operation, empty, "invalidResponse", FailureKind.PROTOCOL, "invalid account JSON")
        elements = document.get("elements")
        metadata = document.get("metadata", {})
        next_token = metadata.get("nextPageToken", "") if isinstance(metadata, dict) else None
        if (
            not isinstance(elements, list)
            or len(elements) > page_size
            or not isinstance(next_token, str)
            or not _safe_page_token(next_token)
        ):
            return _branch(operation, empty, "invalidResponse", FailureKind.PROTOCOL, "invalid account JSON")
        accounts: list[AdAccount] = []
        seen: set[int] = set()
        for item in elements:
            account_id = item.get("id") if isinstance(item, dict) else None
            name = item.get("name") if isinstance(item, dict) else None
            if (
                not isinstance(account_id, int)
                or isinstance(account_id, bool)
                or account_id <= 0
                or account_id > 9_007_199_254_740_991
                or not isinstance(name, str)
                or not name.strip()
                or account_id in seen
            ):
                return _branch(
                    operation, empty, "invalidResponse", FailureKind.PROTOCOL, "invalid account JSON"
                )
            seen.add(account_id)
            accounts.append(AdAccount(str(account_id), name))
        return QueryAttempt.branch_result("listed", AdAccountsPage(tuple(accounts), next_token), Receipt())


_GROUP_STATUSES = frozenset(
    {"ACTIVE", "ARCHIVED", "CANCELED", "DRAFT", "PAUSED", "PENDING_DELETION", "REMOVED"}
)
_CAMPAIGN_STATUSES = _GROUP_STATUSES | {"COMPLETED"}
_CREATIVE_PREFIX = "urn:li:sponsoredCreative:"
_CAMPAIGN_PREFIX = "urn:li:sponsoredCampaign:"
_DECIMAL_ID = re.compile(r"[1-9][0-9]{0,15}")


class ListCampaignGroupsOperation:
    """List one page of campaign groups matching a status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated campaign group Query contract."""
        return definitions.LIST_CAMPAIGN_GROUPS_DEFINITION

    async def invoke(self, call: Call, input: ListCampaignGroupsInput) -> QueryAttempt[CampaignGroupsPage]:
        """Read one bounded group page from the account."""
        operation = "listCampaignGroups"
        empty = CampaignGroupsPage()
        if not _valid_campaign_search(
            input.account_id, input.status, _GROUP_STATUSES, input.page_size, input.page_token
        ):
            return _branch(
                operation, empty, "defect", FailureKind.VALIDATION, "campaign-group search input is invalid"
            )
        size = input.page_size or 100
        path = _campaign_search_path(
            input.account_id, "adCampaignGroups", input.status, size, input.page_token
        )
        return await _read_page(
            self.client, call, operation, path, size, empty, _project_group, CampaignGroupsPage
        )


class ListCampaignsOperation:
    """List one page of campaigns matching a status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated campaign Query contract."""
        return definitions.LIST_CAMPAIGNS_DEFINITION

    async def invoke(self, call: Call, input: ListCampaignsInput) -> QueryAttempt[CampaignsPage]:
        """Read one bounded campaign page from the account."""
        operation = "listCampaigns"
        empty = CampaignsPage()
        if not _valid_campaign_search(
            input.account_id, input.status, _CAMPAIGN_STATUSES, input.page_size, input.page_token
        ):
            return _branch(
                operation, empty, "defect", FailureKind.VALIDATION, "campaign search input is invalid"
            )
        size = input.page_size or 100
        path = _campaign_search_path(input.account_id, "adCampaigns", input.status, size, input.page_token)
        return await _read_page(
            self.client, call, operation, path, size, empty, _project_campaign, CampaignsPage
        )


class ListCreativesOperation:
    """List one page of creatives associated with a campaign."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated creative finder Query contract."""
        return definitions.LIST_CREATIVES_DEFINITION

    async def invoke(self, call: Call, input: ListCreativesInput) -> QueryAttempt[CreativesPage]:
        """Send one bounded Rest.li FINDER request."""
        operation = "listCreatives"
        empty = CreativesPage()
        if (
            not _decimal_id(input.account_id)
            or not _decimal_id(input.campaign_id)
            or not _valid_page(input.page_size, input.page_token, 100)
        ):
            return _branch(
                operation, empty, "defect", FailureKind.VALIDATION, "creative search input is invalid"
            )
        size = input.page_size or 100
        query = {"campaigns": f"List({_CAMPAIGN_PREFIX}{input.campaign_id})", "q": "criteria"}
        path = _page_path(f"/rest/adAccounts/{input.account_id}/creatives", query, size, input.page_token)
        return await _read_page(
            self.client, call, operation, path, size, empty, _project_creative, CreativesPage, finder=True
        )


class GetAdAccountOperation:
    """Read one LinkedIn advertising account."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated account lookup Query contract."""
        return definitions.GET_AD_ACCOUNT_DEFINITION

    async def invoke(self, call: Call, input: GetAdAccountInput) -> QueryAttempt[AdAccount]:
        """Validate the account ID and return its identity and name."""
        operation = "getAdAccount"
        empty = AdAccount()
        if not _decimal_id(input.id):
            return _branch(operation, empty, "defect", FailureKind.VALIDATION, "account ID is invalid")
        return await _read_resource(
            self.client, call, operation, f"/rest/adAccounts/{input.id}", empty, _project_account
        )


class GetCampaignGroupOperation:
    """Read one campaign group's identity and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated campaign group lookup Query contract."""
        return definitions.GET_CAMPAIGN_GROUP_DEFINITION

    async def invoke(self, call: Call, input: GetCampaignGroupInput) -> QueryAttempt[CampaignGroup]:
        """Read a group scoped to its advertising account."""
        operation = "getCampaignGroup"
        empty = CampaignGroup()
        if not _decimal_id(input.account_id) or not _decimal_id(input.group_id):
            return _branch(
                operation, empty, "defect", FailureKind.VALIDATION, "account or group ID is invalid"
            )
        path = f"/rest/adAccounts/{input.account_id}/adCampaignGroups/{input.group_id}"
        return await _read_resource(self.client, call, operation, path, empty, _project_group)


class GetCampaignOperation:
    """Read one campaign's identity and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated campaign lookup Query contract."""
        return definitions.GET_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: GetCampaignInput) -> QueryAttempt[Campaign]:
        """Read a campaign scoped to its advertising account."""
        operation = "getCampaign"
        empty = Campaign()
        if not _decimal_id(input.account_id) or not _decimal_id(input.campaign_id):
            return _branch(
                operation, empty, "defect", FailureKind.VALIDATION, "account or campaign ID is invalid"
            )
        path = f"/rest/adAccounts/{input.account_id}/adCampaigns/{input.campaign_id}"
        return await _read_resource(self.client, call, operation, path, empty, _project_campaign)


class GetCreativeOperation:
    """Read one creative's identity, campaign, and intended status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated creative lookup Query contract."""
        return definitions.GET_CREATIVE_DEFINITION

    async def invoke(self, call: Call, input: GetCreativeInput) -> QueryAttempt[Creative]:
        """Read a creative using its sponsored creative URN."""
        operation = "getCreative"
        empty = Creative()
        if not _decimal_id(input.account_id) or not _creative_urn(input.creative_urn):
            return _branch(
                operation, empty, "defect", FailureKind.VALIDATION, "account ID or creative URN is invalid"
            )
        path = f"/rest/adAccounts/{input.account_id}/creatives/{input.creative_urn}"
        return await _read_resource(self.client, call, operation, path, empty, _project_creative_lookup)


class _HasIdentity(Protocol):
    @property
    def id(self) -> str: ...


_Entry = TypeVar("_Entry", bound=_HasIdentity)


async def _read_page(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    size: int,
    empty: _Output,
    project: Callable[[object], _Entry | None],
    page: Callable[[tuple[_Entry, ...], str], _Output],
    *,
    finder: bool = False,
) -> QueryAttempt[_Output]:
    exchange = await client.get(call, path, finder=finder)
    failure = _read_failure(operation, empty, exchange)
    if failure is not None:
        return failure
    invalid = "LinkedIn Ads returned invalid resource JSON"
    document = _document(exchange.body)
    elements = document.get("elements") if document is not None else None
    metadata = document.get("metadata") if document is not None else None
    cursor = metadata.get("nextPageToken") if isinstance(metadata, dict) else None
    cursor = "" if cursor is None else cursor
    if (
        not isinstance(elements, list)
        or len(elements) > size
        or (metadata is not None and not isinstance(metadata, dict))
        or not isinstance(cursor, str)
        or not _safe_page_token(cursor)
    ):
        return _branch(operation, empty, "invalidResponse", FailureKind.PROTOCOL, invalid)
    entries: list[_Entry] = []
    seen: set[str] = set()
    for element in elements:
        item = project(element)
        if item is None or item.id in seen:
            return _branch(operation, empty, "invalidResponse", FailureKind.PROTOCOL, invalid)
        seen.add(item.id)
        entries.append(item)
    return QueryAttempt.branch_result("listed", page(tuple(entries), cursor), Receipt())


async def _read_resource(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    empty: _Output,
    project: Callable[[object], _Output | None],
) -> QueryAttempt[_Output]:
    exchange = await client.get(call, path)
    failure = _read_failure(operation, empty, exchange, lookup=True)
    if failure is not None:
        return failure
    result = project(_document(exchange.body))
    if result is None:
        return _branch(
            operation,
            empty,
            "invalidResponse",
            FailureKind.PROTOCOL,
            "LinkedIn Ads returned invalid resource JSON",
        )
    return QueryAttempt.branch_result("found", result, Receipt())


def _decimal_id(value: str) -> bool:
    return bool(_DECIMAL_ID.fullmatch(value))


def _creative_urn(value: str) -> bool:
    return value.startswith(_CREATIVE_PREFIX) and _decimal_id(value[len(_CREATIVE_PREFIX) :])


def _valid_page(page_size: int, page_token: str, maximum: int) -> bool:
    return type(page_size) is int and 0 <= page_size <= maximum and _safe_page_token(page_token)


def _valid_campaign_search(
    account_id: str, status: str, statuses: frozenset[str], page_size: int, page_token: str
) -> bool:
    return _decimal_id(account_id) and status in statuses and _valid_page(page_size, page_token, 1000)


def _page_path(path: str, query: dict[str, str], size: int, token: str) -> str:
    params = {**query, "pageSize": str(size)}
    if token:
        params["pageToken"] = token
    return path + "?" + urlencode(sorted(params.items()))


def _campaign_search_path(account_id: str, collection: str, status: str, size: int, token: str) -> str:
    query = {"q": "search", "search": f"(status:(values:List({status})))"}
    return _page_path(f"/rest/adAccounts/{account_id}/{collection}", query, size, token)


def _project_account(value: object) -> AdAccount | None:
    if not isinstance(value, dict):
        return None
    raw_id = value.get("id")
    name = value.get("name")
    identity = str(raw_id) if type(raw_id) is int or isinstance(raw_id, str) else ""
    if not _decimal_id(identity) or not isinstance(name, str) or not name.strip():
        return None
    return AdAccount(identity, name)


def _project_group(value: object) -> CampaignGroup | None:
    account = _project_account(value)
    status = value.get("status") if isinstance(value, dict) else None
    if account is None or not isinstance(status, str) or status not in _GROUP_STATUSES:
        return None
    return CampaignGroup(account.id, account.name, status)


def _project_campaign(value: object) -> Campaign | None:
    account = _project_account(value)
    status = value.get("status") if isinstance(value, dict) else None
    if account is None or not isinstance(status, str) or status not in _CAMPAIGN_STATUSES:
        return None
    return Campaign(account.id, account.name, status)


def _project_creative(value: object) -> Creative | None:
    if not isinstance(value, dict):
        return None
    identity, campaign, status = value.get("id"), value.get("campaign"), value.get("intendedStatus")
    if not (
        isinstance(identity, str)
        and identity.startswith(_CREATIVE_PREFIX)
        and isinstance(campaign, str)
        and campaign.startswith(_CAMPAIGN_PREFIX)
        and isinstance(status, str)
        and status
    ):
        return None
    return Creative(identity, campaign, status)


def _project_creative_lookup(value: object) -> Creative | None:
    creative = _project_creative(value)
    return creative if creative is not None and _creative_urn(creative.id) else None
