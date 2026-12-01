# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Ads campaign Queries and repeatable or fenced Mutations."""

from __future__ import annotations

import json
import re
from datetime import datetime
from functools import partial
from typing import Any, TypeVar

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
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import (
    CREATE_CAMPAIGN_DEFINITION,
    GET_CAMPAIGN_DEFINITION,
    LIST_CAMPAIGNS_DEFINITION,
    REMOVE_CAMPAIGN_DEFINITION,
    UPDATE_CAMPAIGN_STATUS_DEFINITION,
)
from .client import Client, Exchange
from .models import (
    Campaign,
    CampaignMetrics,
    CampaignMutationResult,
    CampaignPage,
    CampaignRow,
    CreateCampaignInput,
    GetCampaignInput,
    ListCampaignsInput,
    UpdateCampaignStatusInput,
)

_CAMPAIGN_SELECT = (
    "SELECT campaign.resource_name, campaign.id, campaign.name, campaign.status, "
    "campaign.advertising_channel_type, campaign.campaign_budget, metrics.impressions, "
    "metrics.clicks, metrics.cost_micros FROM campaign"
)
_NUMERIC_ID = re.compile(r"[0-9]{1,20}")
_BUDGET_NAME = re.compile(r"customers/([0-9]{1,20})/campaignBudgets/[0-9]{1,20}")
_CAMPAIGN_STATUSES = ("ENABLED", "PAUSED", "REMOVED")
_DATE_RANGES = ("TODAY", "YESTERDAY", "LAST_7_DAYS", "LAST_30_DAYS", "THIS_MONTH", "LAST_MONTH")
_EU_DECLARATIONS = ("DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING", "CONTAINS_EU_POLITICAL_ADVERTISING")
_REFUSALS = (400, 401, 403, 404, 411, 413, 414, 415, 422)
_Output = TypeVar("_Output")


class ListCampaignsOperation:
    """Read one filtered campaign page and its performance totals."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated page Query."""
        return LIST_CAMPAIGNS_DEFINITION

    async def invoke(self, call: Call, input: ListCampaignsInput) -> QueryAttempt[CampaignPage]:
        """Validate filters before building the search query."""
        operation = "listCampaigns"
        empty = CampaignPage()
        if (
            not _valid_ids(input.customer_id, input.manager_customer_id)
            or (input.status and input.status not in _CAMPAIGN_STATUSES)
            or (input.date_range and input.date_range not in _DATE_RANGES)
            or len(input.page_token.encode()) > 2048
        ):
            return _query_branch(
                operation, "defect", empty, FailureKind.VALIDATION, "customer ID or filter is invalid"
            )
        query = _CAMPAIGN_SELECT + " WHERE campaign.id > 0"
        if input.status:
            query += " AND campaign.status = " + input.status
        if input.date_range:
            query += " AND segments.date DURING " + input.date_range
        response = await self.client.post(
            call,
            _search_path(input.customer_id),
            _encode({"query": query, "pageToken": input.page_token}),
            input.manager_customer_id,
        )
        outcome = _query_outcome(operation, response, empty)
        if outcome is not None:
            return outcome
        page = _decode_page(response.body)
        if page is None:
            return _query_branch(
                operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "Google Ads returned invalid campaign JSON",
            )
        return QueryAttempt.branch_result("listed", page, Receipt())


class GetCampaignOperation:
    """Read one campaign selected by its account and campaign IDs."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated campaign lookup Query."""
        return GET_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: GetCampaignInput) -> QueryAttempt[CampaignRow]:
        """Read a matching campaign and its selected metrics."""
        operation = "getCampaign"
        empty = CampaignRow()
        if not _valid_campaign(input.customer_id, input.manager_customer_id, input.campaign_id):
            return _query_branch(
                operation,
                "defect",
                empty,
                FailureKind.VALIDATION,
                "customer, manager, or campaign ID is invalid",
            )
        body = _encode({"query": _CAMPAIGN_SELECT + " WHERE campaign.id = " + input.campaign_id})
        response = await self.client.post(
            call, _search_path(input.customer_id), body, input.manager_customer_id
        )
        outcome = _query_outcome(operation, response, empty)
        if outcome is not None:
            return outcome
        page = _decode_page(response.body)
        if page is None or len(page.rows) > 1:
            return _query_branch(
                operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "Google Ads returned invalid campaign JSON",
            )
        if not page.rows:
            return _query_branch(
                operation, "notFound", empty, FailureKind.NOT_FOUND, "campaign was not found"
            )
        return QueryAttempt.branch_result("found", page.rows[0], Receipt())


class CreateCampaignOperation:
    """Create a paused Search campaign with a durable send cap."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated fenced campaign creation contract."""
        return CREATE_CAMPAIGN_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateCampaignInput) -> IdempotencyKey:
        """Use the stable Dex call identity for checkpointing."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateCampaignInput) -> MutationAttempt[CampaignMutationResult]:
        """Create a paused campaign in the supplied account with its existing budget."""
        operation = "createCampaign"
        budget = _BUDGET_NAME.fullmatch(input.campaign_budget)
        if (
            not _valid_ids(input.customer_id, input.manager_customer_id)
            or budget is None
            or budget[1] != input.customer_id
            or not input.name.strip()
            or len(input.name.encode()) > 255
            or input.contains_eu_political_advertising not in _EU_DECLARATIONS
        ):
            return _mutation_branch(
                operation,
                "defect",
                FailureKind.VALIDATION,
                "campaign identity, budget, name, or EU declaration is invalid",
            )
        body = _encode(
            {
                "operations": [
                    {
                        "create": {
                            "name": input.name,
                            "campaignBudget": input.campaign_budget,
                            "advertisingChannelType": "SEARCH",
                            "status": "PAUSED",
                            "manualCpc": {},
                            "containsEuPoliticalAdvertising": input.contains_eu_political_advertising,
                        }
                    }
                ]
            }
        )
        try:
            fence = Fence(
                call,
                CREATE_CAMPAIGN_DEFINITION.step_defaults.execute_method_timeout,
                max_sends=call.max_sends,
            )
        except ValueError:
            return _mutation_branch(
                operation, "defect", FailureKind.LOCAL_DEFECT, "dispatch fence is unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "campaign dispatch checkpoint is unreadable"
            )
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain(call, "a previous create cannot be confirmed")
        try:
            response = await fence.dispatch(
                partial(
                    self._dispatch, call, _mutate_path(input.customer_id), body, input.manager_customer_id
                )
            )
        except (CheckpointError, InsufficientAttemptTimeError):
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "campaign write was not dispatched")
        except TimeoutError:
            response = Exchange(error="request")
        prior = decision.prior_send_upper_bound
        if response.error == "credential":
            if prior or response.status:
                return _create_unknown(
                    call,
                    prior,
                    FailureKind.AVAILABILITY,
                    "campaign creation cannot be confirmed after credentials became unavailable",
                )
            try:
                await fence.record_not_sent()
            except CheckpointError:
                return _mutation_retry(
                    operation, FailureKind.AVAILABILITY, "credential checkpoint is unavailable"
                )
            return _mutation_branch(
                operation, "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        if response.status in (429, 503):
            if not await _record_resend(fence):
                return _mutation_retry(operation, FailureKind.AVAILABILITY, "retry checkpoint is unavailable")
            return _mutation_retry(
                operation, _retry_kind(response.status), "Google Ads asked to retry", response.retry_after
            )
        if response.error or response.status == 408 or response.status >= 500:
            return _create_unknown(
                call,
                prior,
                FailureKind.AVAILABILITY,
                "campaign create outcome is unknown",
                response.retry_after,
            )
        if response.status == 200:
            result = _decode_mutation(response.body)
            if result is None:
                return _create_unknown(
                    call,
                    prior,
                    FailureKind.PROTOCOL,
                    "Google Ads accepted a campaign but returned invalid JSON",
                )
            try:
                await fence.record_provider_id(result.resource_name)
            except CheckpointError:
                # The send claim remains durable if saving the provider ID fails.
                pass
            return MutationAttempt.branch_result("created", result, _receipt(call, result.resource_name))
        if not _is_definite_refusal(response) or prior:
            return _create_unknown(
                call,
                prior,
                FailureKind.AVAILABILITY,
                "a previous campaign create cannot be ruled out",
                response.retry_after,
            )
        if not await _record_resend(fence):
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "campaign refusal checkpoint is unavailable"
            )
        return _mutation_branch(
            operation,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Google Ads rejected HTTP {response.status}",
        )

    async def _dispatch(
        self, call: Call, path: str, body: bytes, manager: str, _deadline: datetime
    ) -> Exchange:
        return await self.client.post(call, path, body, manager)


class UpdateCampaignStatusOperation:
    """Replace a campaign's serving status with an absolute value."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated status Mutation."""
        return UPDATE_CAMPAIGN_STATUS_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateCampaignStatusInput) -> IdempotencyKey:
        """Use the stable Dex call identity for the update receipt."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: UpdateCampaignStatusInput
    ) -> MutationAttempt[CampaignMutationResult]:
        """Set the requested serving status and retry unknown results."""
        operation = "updateCampaignStatus"
        if not _valid_campaign(
            input.customer_id, input.manager_customer_id, input.campaign_id
        ) or input.status not in ("ENABLED", "PAUSED"):
            return _mutation_branch(
                operation, "defect", FailureKind.VALIDATION, "campaign identity or status is invalid"
            )
        name = _resource_name(input.customer_id, input.campaign_id)
        body = _encode(
            {
                "operations": [
                    {"updateMask": "status", "update": {"resourceName": name, "status": input.status}}
                ]
            }
        )
        response = await self.client.post(
            call, _mutate_path(input.customer_id), body, input.manager_customer_id
        )
        return _safe_mutation(call, operation, response, "updated")


class RemoveCampaignOperation:
    """Mark a campaign as removed using its provider resource name."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated removal Mutation."""
        return REMOVE_CAMPAIGN_DEFINITION

    def idempotency_key(self, call_id: CallID, input: GetCampaignInput) -> IdempotencyKey:
        """Use the stable Dex call identity for the removal receipt."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: GetCampaignInput) -> MutationAttempt[CampaignMutationResult]:
        """Remove a campaign by numeric account and campaign IDs."""
        operation = "removeCampaign"
        if not _valid_campaign(input.customer_id, input.manager_customer_id, input.campaign_id):
            return _mutation_branch(
                operation, "defect", FailureKind.VALIDATION, "campaign identity is invalid"
            )
        body = _encode({"operations": [{"remove": _resource_name(input.customer_id, input.campaign_id)}]})
        response = await self.client.post(
            call, _mutate_path(input.customer_id), body, input.manager_customer_id
        )
        return _safe_mutation(call, operation, response, "removed")


def _valid_ids(customer: str, manager: str) -> bool:
    return _NUMERIC_ID.fullmatch(customer) is not None and (
        not manager or _NUMERIC_ID.fullmatch(manager) is not None
    )


def _valid_campaign(customer: str, manager: str, campaign: str) -> bool:
    return _valid_ids(customer, manager) and _NUMERIC_ID.fullmatch(campaign) is not None


def _search_path(customer: str) -> str:
    return f"/v26/customers/{customer}/googleAds:search"


def _mutate_path(customer: str) -> str:
    return f"/v26/customers/{customer}/campaigns:mutate"


def _resource_name(customer: str, campaign: str) -> str:
    return f"customers/{customer}/campaigns/{campaign}"


def _encode(value: object) -> bytes:
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode()


def _object(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError
    return value


def _string(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _decode_page(body: bytes) -> CampaignPage | None:
    try:
        data = _object(json.loads(body))
        results = data.get("results")
        if not isinstance(results, list) or len(results) > 10_000:
            return None
        rows = []
        for raw in results:
            row = _object(raw)
            campaign = _object(row.get("campaign"))
            name = _string(campaign, "resourceName")
            if not name.startswith("customers/"):
                return None
            metrics = _object(row.get("metrics"))
            rows.append(
                CampaignRow(
                    Campaign(
                        name,
                        _string(campaign, "id"),
                        _string(campaign, "name"),
                        _string(campaign, "status"),
                        _string(campaign, "advertisingChannelType"),
                        _string(campaign, "campaignBudget"),
                    ),
                    CampaignMetrics(
                        _string(metrics, "impressions"),
                        _string(metrics, "clicks"),
                        _string(metrics, "costMicros"),
                    ),
                )
            )
        return CampaignPage(tuple(rows), _string(data, "nextPageToken"))
    except (TypeError, ValueError):
        return None


def _decode_mutation(body: bytes) -> CampaignMutationResult | None:
    try:
        data = _object(json.loads(body))
        rows = data.get("results")
        if "partialFailureError" in data or not isinstance(rows, list) or len(rows) != 1:
            return None
        name = _string(_object(rows[0]), "resourceName")
        return CampaignMutationResult(name) if name.startswith("customers/") else None
    except (TypeError, ValueError):
        return None


def _is_definite_refusal(response: Exchange) -> bool:
    if response.status not in _REFUSALS:
        return False
    try:
        data = _object(json.loads(response.body))
        error = _object(data.get("error"))
        return (
            error.get("code") == response.status
            and bool(_string(error, "status") and _string(error, "message"))
            and data.get("results") is None
        )
    except (TypeError, ValueError):
        return False


def _retry_kind(status: int) -> FailureKind:
    return FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY


def _query_outcome(operation: str, response: Exchange, empty: _Output) -> QueryAttempt[_Output] | None:
    if response.error == "credential":
        return _query_branch(
            operation, "defect", empty, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
        )
    if response.error == "too_large":
        return _query_branch(
            operation,
            "invalidResponse",
            empty,
            FailureKind.RESPONSE_TOO_LARGE,
            "Google Ads response exceeded the limit",
        )
    if response.error:
        return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT, "Google Ads request failed"))
    if response.status in (408, 429) or response.status >= 500:
        return QueryAttempt.retry(
            _failure(operation, _retry_kind(response.status), "Google Ads asked to retry"),
            response.retry_after,
        )
    if response.status != 200:
        return _query_branch(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Google Ads rejected HTTP {response.status}",
        )
    return None


def _safe_mutation(
    call: Call, operation: str, response: Exchange, success: str
) -> MutationAttempt[CampaignMutationResult]:
    if response.error == "credential":
        if response.status:
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "campaign write response cannot be confirmed"
            )
        return _mutation_branch(
            operation, "defect", FailureKind.AUTHENTICATION, "connection credentials are unavailable"
        )
    if response.error == "too_large":
        return _mutation_retry(
            operation, FailureKind.RESPONSE_TOO_LARGE, "Google Ads response exceeded the limit"
        )
    if response.error:
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Google Ads request failed")
    if response.status in (408, 429) or response.status >= 500:
        return _mutation_retry(
            operation, _retry_kind(response.status), "Google Ads asked to retry", response.retry_after
        )
    if response.status != 200:
        if not _is_definite_refusal(response):
            return _mutation_retry(
                operation,
                FailureKind.AVAILABILITY,
                "campaign response does not prove refusal",
                response.retry_after,
            )
        return _mutation_branch(
            operation,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Google Ads rejected HTTP {response.status}",
        )
    result = _decode_mutation(response.body)
    if result is None:
        return _mutation_retry(operation, FailureKind.PROTOCOL, "Google Ads returned invalid campaign JSON")
    return MutationAttempt.branch_result(success, result, _receipt(call, result.resource_name))


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "google-ads", operation, message)


def _query_branch(
    operation: str, branch: str, value: _Output, kind: FailureKind, message: str
) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _mutation_branch(
    operation: str, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[CampaignMutationResult]:
    return MutationAttempt.branch_result(
        branch, CampaignMutationResult(), Receipt(), _failure(operation, kind, message)
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[CampaignMutationResult]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _receipt(call: Call, name: str) -> Receipt:
    return Receipt(
        call_id=call.id, idempotency_key=call.idempotency_key, provider="google-ads", provider_object_id=name
    )


def _uncertain(call: Call, message: str) -> MutationAttempt[CampaignMutationResult]:
    return MutationAttempt.uncertain(
        CampaignMutationResult(),
        _failure("createCampaign", FailureKind.TRANSPORT, message),
        _receipt(call, ""),
    )


def _create_unknown(
    call: Call, prior: int, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[CampaignMutationResult]:
    if prior + 1 >= call.max_sends:
        return _uncertain(call, message)
    return _mutation_retry("createCampaign", kind, message, delay)


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True
