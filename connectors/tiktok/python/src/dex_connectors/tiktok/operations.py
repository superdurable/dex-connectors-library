# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Queries and mutations for TikTok advertising resources."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Generic, TypeVar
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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import (
    CREATE_AD_DEFINITION,
    CREATE_ADGROUP_DEFINITION,
    CREATE_CAMPAIGN_DEFINITION,
    LIST_ADGROUPS_DEFINITION,
    LIST_ADS_DEFINITION,
    UPDATE_AD_DEFINITION,
    UPDATE_AD_STATUS_DEFINITION,
    UPDATE_ADGROUP_DEFINITION,
    UPDATE_ADGROUP_STATUS_DEFINITION,
    UPDATE_CAMPAIGN_DEFINITION,
    UPDATE_CAMPAIGN_STATUS_DEFINITION,
)
from .client import (
    _CODE_RATE_LIMITED,
    Client,
    _decode_listing,
    _Exchange,
    _is_system_error_code,
    _valid_decimal_id,
)
from .models import (
    AdgroupsPage,
    AdgroupWriteResult,
    AdsPage,
    AdvertisingResourceMetadata,
    AdvertisingStatusResult,
    AdWriteResult,
    CampaignWriteResult,
    CreateAdgroupInput,
    CreateAdInput,
    CreateCampaignInput,
    ListAdgroupsInput,
    ListAdsInput,
    UpdateAdgroupInput,
    UpdateAdgroupStatusInput,
    UpdateAdInput,
    UpdateAdStatusInput,
    UpdateCampaignInput,
    UpdateCampaignStatusInput,
)

Input = TypeVar("Input")
Output = TypeVar("Output")
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


class _AdvertisingQuery(Generic[Input, Output]):
    _definition: QueryDefinition
    _resource: str
    _empty: Callable[[], Output]
    _output: Callable[[tuple[AdvertisingResourceMetadata, ...], int, int], Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("TikTok client is required")
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        """Validate pagination and project the listed identities."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        advertiser_id, page, size = _list_input(input)
        if not _valid_decimal_id(advertiser_id) or not 0 <= page <= 1_000_000 or not 0 <= size <= 1000:
            return _query_branch(operation, "defect", empty, FailureKind.VALIDATION)
        page, size = page or 1, size or 10
        response = await self._client._get(call, advertiser_id, page, size, self._resource)
        if response.error == "credential":
            return _query_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
        if response.error == "request":
            return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT), response.retry_after)
        if response.status == 429:
            return QueryAttempt.retry(_failure(operation, FailureKind.RATE_LIMIT), response.retry_after)
        if response.status == 408 or response.status >= 500:
            return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY), response.retry_after)
        if response.status != 200:
            return _query_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        if response.error == "too_large":
            return _query_branch(operation, "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE)
        if response.error:
            return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT), response.retry_after)
        try:
            records, total_pages, code = _decode_listing(response.body, page, size, self._resource)
        except ValueError:
            return _query_branch(operation, "invalidResponse", empty, FailureKind.PROTOCOL)
        if code == _CODE_RATE_LIMITED:
            return QueryAttempt.retry(_failure(operation, FailureKind.RATE_LIMIT), response.retry_after)
        if _is_system_error_code(code):
            return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY), response.retry_after)
        if code:
            return _query_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        items = tuple(AdvertisingResourceMetadata(identifier, name) for identifier, name in records)
        return QueryAttempt.branch_result("listed", self._output(items, page, total_pages), Receipt())


def _list_input(input: object) -> tuple[str, int, int]:
    if isinstance(input, (ListAdgroupsInput, ListAdsInput)):
        if type(input.page) is int and type(input.page_size) is int:
            return input.advertiser_id, input.page, input.page_size
    return "", 0, 0


@dataclass(frozen=True, slots=True)
class _Write:
    path: str
    payload: dict[str, Any]
    resource_id: str = ""
    status: str = ""


class _AdvertisingMutation(Generic[Input, Output]):
    _definition: MutationDefinition
    _resource: str
    _empty: Callable[[], Output]
    _request: Callable[[Input], _Write]
    _output: Callable[[str, str], Output]
    _create_resource = False

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("TikTok client is required")
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract and send policy."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        """Return the stable Dex receipt identity. TikTok does not deduplicate by it."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        """Validate and execute the selected TikTok write."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            write = self._request(input)
        except ValueError:
            return _branch(operation, "defect", empty, FailureKind.VALIDATION)
        try:
            body = json.dumps(
                write.payload, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).encode()
        except (ValueError, OverflowError):
            return _branch(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
        if self._create_resource:
            return await self._create(call, operation, write, body, empty)
        response = await self._client._request(call, "POST", write.path, body)
        if response.error == "credential":
            return _branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
        if response.error == "request":
            return _retry(operation, FailureKind.TRANSPORT)
        if response.status == 429:
            return _retry(operation, FailureKind.RATE_LIMIT, response.retry_after)
        if response.status == 408 or response.status >= 500:
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        if response.status != 200:
            if _definite_refusal(response):
                return _branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        detail_delay = response.retry_after if write.status else 0
        if response.error == "too_large":
            return _retry(operation, FailureKind.RESPONSE_TOO_LARGE, detail_delay)
        if response.error:
            return _retry(operation, FailureKind.TRANSPORT, detail_delay)
        try:
            code, _ = _envelope(response.body)
        except ValueError:
            return _retry(operation, FailureKind.PROTOCOL, detail_delay)
        if code == _CODE_RATE_LIMITED:
            return _retry(operation, FailureKind.RATE_LIMIT, response.retry_after)
        if code != 0:
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        return MutationAttempt.branch_result(
            "updated", self._output(write.resource_id, write.status), Receipt()
        )

    async def _create(
        self, call: Call, operation: str, write: _Write, body: bytes, empty: Output
    ) -> MutationAttempt[Output]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _branch(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _retry(operation, FailureKind.AVAILABILITY)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain(operation, empty, FailureKind.AVAILABILITY)

        async def send(deadline: datetime) -> _Exchange:
            return await self._client._request(call, "POST", write.path, body, deadline)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return _retry(operation, FailureKind.TRANSPORT)
        if response.status in (429, 503) and not await _record_can_resend(fence):
            return _retry(operation, FailureKind.AVAILABILITY)
        if response.error == "credential":
            return _branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
        if response.status == 429:
            return _retry(operation, FailureKind.RATE_LIMIT, response.retry_after)
        if response.status == 503:
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        at_cap = decision.prior_send_upper_bound + 1 >= call.max_sends
        if response.status != 200 or response.error:
            if not decision.prior_send_upper_bound and _definite_refusal(response):
                await _record_can_resend(fence)
                return _branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
            return _unknown(operation, empty, at_cap, FailureKind.AVAILABILITY, response.retry_after)
        try:
            code, document = _envelope(response.body)
            identifier = _created_identity(document, self._resource)
        except ValueError:
            return _unknown(operation, empty, at_cap, FailureKind.PROTOCOL)
        if code == _CODE_RATE_LIMITED:
            if not await _record_can_resend(fence):
                return _retry(operation, FailureKind.AVAILABILITY)
            return _retry(operation, FailureKind.RATE_LIMIT, response.retry_after)
        if code != 0:
            return _unknown(operation, empty, at_cap, FailureKind.AVAILABILITY, response.retry_after)
        if not _valid_decimal_id(identifier):
            return _unknown(operation, empty, at_cap, FailureKind.PROTOCOL)
        try:
            await fence.record_provider_id(identifier)
        except (CheckpointError, DispatchNotAllowedError):
            # The provider already confirmed creation.
            pass
        return MutationAttempt.branch_result("created", self._output(identifier, ""), Receipt())


def _envelope(body: bytes) -> tuple[int, dict[str, Any]]:
    document = json.loads(body)
    if not isinstance(document, dict) or type(document.get("code")) is not int:
        raise ValueError("missing API code")
    return document["code"], document


def _created_identity(document: dict[str, Any], resource: str) -> str:
    data = document.get("data")
    if data is None:
        return ""
    if not isinstance(data, dict):
        raise ValueError("invalid resource data")
    if resource == "ad":
        ids = data.get("ad_ids")
        if ids is None:
            return ""
        if not isinstance(ids, list) or any(
            value is not None and not isinstance(value, str) for value in ids
        ):
            raise ValueError("invalid ad IDs")
        return (ids[0] or "") if len(ids) == 1 else ""
    identifier = data.get(resource + "_id")
    if identifier is None:
        return ""
    if not isinstance(identifier, str):
        raise ValueError("invalid resource ID")
    return identifier


def _definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        code, document = _envelope(response.body)
    except ValueError:
        return False
    return (
        code != 0
        and isinstance(document.get("message"), str)
        and bool(document["message"])
        and "data" not in document
    )


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "tiktok-business", operation, "TikTok " + kind.value.lower().replace("_", " "))


def _query_branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _retry(operation: str, kind: FailureKind, after: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), after)


def _uncertain(operation: str, empty: Output, kind: FailureKind) -> MutationAttempt[Output]:
    return MutationAttempt.uncertain(empty, _failure(operation, kind), Receipt())


def _unknown(
    operation: str, empty: Output, at_cap: bool, kind: FailureKind, after: float = 0
) -> MutationAttempt[Output]:
    return _uncertain(operation, empty, kind) if at_cap else _retry(operation, kind, after)


def _id(value: str) -> str:
    if not _valid_decimal_id(value):
        raise ValueError("invalid resource ID")
    return value


def _nonblank(value: str) -> str:
    if not value.strip():
        raise ValueError("a nonblank value is required")
    return value


def _landing_page(value: str) -> str:
    parsed = urlsplit(value)
    if (
        not value.startswith("https://")
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("invalid landing page URL")
    return value


def _create_campaign(input: CreateCampaignInput) -> _Write:
    payload = {
        "advertiser_id": _id(input.advertiser_id),
        "campaign_name": _nonblank(input.name),
        "objective_type": _nonblank(input.objective_type),
    }
    if input.budget < 0 or (input.budget > 0 and not input.budget_mode):
        raise ValueError("invalid campaign budget")
    fields: dict[str, Any] = dict(payload)
    if input.budget_mode:
        fields["budget_mode"] = input.budget_mode
    if input.budget > 0:
        fields["budget"] = input.budget
    return _Write("/campaign/create/", fields)


def _create_adgroup(input: CreateAdgroupInput) -> _Write:
    if input.budget <= 0:
        raise ValueError("invalid ad group budget")
    payload = {
        "advertiser_id": _id(input.advertiser_id),
        "campaign_id": _id(input.campaign_id),
        "adgroup_name": _nonblank(input.name),
        "billing_event": _nonblank(input.billing_event),
        "budget": input.budget,
        "budget_mode": _nonblank(input.budget_mode),
        "optimization_goal": _nonblank(input.optimization_goal),
        "pacing": _nonblank(input.pacing),
        "schedule_start_time": _nonblank(input.schedule_start_time),
        "schedule_type": _nonblank(input.schedule_type),
    }
    if input.schedule_end_time:
        payload["schedule_end_time"] = input.schedule_end_time
    if input.location_ids:
        payload["location_ids"] = [_id(value) for value in input.location_ids]
    return _Write("/adgroup/create/", payload)


def _create_ad(input: CreateAdInput) -> _Write:
    creative = {
        "ad_name": _nonblank(input.name),
        "ad_text": _nonblank(input.text),
        "ad_format": "SINGLE_VIDEO",
        "video_id": _nonblank(input.video_id),
        "image_ids": [_nonblank(input.image_id)],
        "identity_id": _nonblank(input.identity_id),
        "identity_type": _nonblank(input.identity_type),
        "call_to_action": _nonblank(input.call_to_action),
        "landing_page_url": _landing_page(input.landing_page_url),
    }
    return _Write(
        "/ad/create/",
        {
            "advertiser_id": _id(input.advertiser_id),
            "adgroup_id": _id(input.adgroup_id),
            "creatives": [creative],
        },
    )


def _update_budget(
    resource: str, advertiser: str, identity: str, name: str | None, budget: float | None
) -> _Write:
    if name is None and budget is None:
        raise ValueError("expected a replacement name or budget")
    payload: dict[str, Any] = {"advertiser_id": _id(advertiser), resource + "_id": _id(identity)}
    if name is not None:
        payload[resource + "_name"] = _nonblank(name)
    if budget is not None:
        if budget <= 0:
            raise ValueError("invalid replacement budget")
        payload["budget"] = budget
    return _Write("/" + resource + "/update/", payload, identity)


def _update_ad(input: UpdateAdInput) -> _Write:
    if input.name is None and input.text is None:
        raise ValueError("expected a replacement name or text")
    creative = {"ad_id": _id(input.ad_id)}
    if input.name is not None:
        creative["ad_name"] = _nonblank(input.name)
    if input.text is not None:
        creative["ad_text"] = _nonblank(input.text)
    return _Write(
        "/ad/update/",
        {
            "advertiser_id": _id(input.advertiser_id),
            "adgroup_id": _id(input.adgroup_id),
            "creatives": [creative],
            "patch_update": True,
        },
        input.ad_id,
    )


def _update_status(resource: str, advertiser: str, identity: str, status: str) -> _Write:
    if status not in ("ENABLE", "DISABLE", "DELETE"):
        raise ValueError("invalid operation status")
    return _Write(
        "/" + resource + "/status/update/",
        {
            "advertiser_id": _id(advertiser),
            resource + "_ids": [_id(identity)],
            "operation_status": status,
        },
        identity,
        status,
    )


class CreateAdOperation(_AdvertisingMutation[CreateAdInput, AdWriteResult]):
    """Create a regular single-video ad."""

    _definition = CREATE_AD_DEFINITION
    _resource = "ad"
    _empty = staticmethod(AdWriteResult)
    _create_resource = True
    _request = staticmethod(_create_ad)
    _output = staticmethod(lambda identifier, _status: AdWriteResult(identifier))


class UpdateAdOperation(_AdvertisingMutation[UpdateAdInput, AdWriteResult]):
    """Replace an ad's name or text."""

    _definition = UPDATE_AD_DEFINITION
    _resource = "ad"
    _empty = staticmethod(AdWriteResult)
    _request = staticmethod(_update_ad)
    _output = staticmethod(lambda identifier, _status: AdWriteResult(identifier))


class CreateAdgroupOperation(_AdvertisingMutation[CreateAdgroupInput, AdgroupWriteResult]):
    """Create a regular ad group."""

    _definition = CREATE_ADGROUP_DEFINITION
    _resource = "adgroup"
    _empty = staticmethod(AdgroupWriteResult)
    _create_resource = True
    _request = staticmethod(_create_adgroup)
    _output = staticmethod(lambda identifier, _status: AdgroupWriteResult(identifier))


class UpdateAdgroupOperation(_AdvertisingMutation[UpdateAdgroupInput, AdgroupWriteResult]):
    """Replace an ad group name or budget."""

    _definition = UPDATE_ADGROUP_DEFINITION
    _resource = "adgroup"
    _empty = staticmethod(AdgroupWriteResult)
    _request = staticmethod(
        lambda input: _update_budget(
            "adgroup", input.advertiser_id, input.adgroup_id, input.name, input.budget
        )
    )
    _output = staticmethod(lambda identifier, _status: AdgroupWriteResult(identifier))


class CreateCampaignOperation(_AdvertisingMutation[CreateCampaignInput, CampaignWriteResult]):
    """Create a regular campaign."""

    _definition = CREATE_CAMPAIGN_DEFINITION
    _resource = "campaign"
    _empty = staticmethod(CampaignWriteResult)
    _create_resource = True
    _request = staticmethod(_create_campaign)
    _output = staticmethod(lambda identifier, _status: CampaignWriteResult(identifier))


class UpdateCampaignOperation(_AdvertisingMutation[UpdateCampaignInput, CampaignWriteResult]):
    """Replace a campaign name or budget."""

    _definition = UPDATE_CAMPAIGN_DEFINITION
    _resource = "campaign"
    _empty = staticmethod(CampaignWriteResult)
    _request = staticmethod(
        lambda input: _update_budget(
            "campaign", input.advertiser_id, input.campaign_id, input.name, input.budget
        )
    )
    _output = staticmethod(lambda identifier, _status: CampaignWriteResult(identifier))


class UpdateCampaignStatusOperation(_AdvertisingMutation[UpdateCampaignStatusInput, AdvertisingStatusResult]):
    """Set a campaign status."""

    _definition = UPDATE_CAMPAIGN_STATUS_DEFINITION
    _resource = "campaign"
    _empty = staticmethod(AdvertisingStatusResult)
    _request = staticmethod(
        lambda input: _update_status(
            "campaign", input.advertiser_id, input.campaign_id, input.operation_status
        )
    )
    _output = staticmethod(AdvertisingStatusResult)


class UpdateAdgroupStatusOperation(_AdvertisingMutation[UpdateAdgroupStatusInput, AdvertisingStatusResult]):
    """Set an ad group status."""

    _definition = UPDATE_ADGROUP_STATUS_DEFINITION
    _resource = "adgroup"
    _empty = staticmethod(AdvertisingStatusResult)
    _request = staticmethod(
        lambda input: _update_status("adgroup", input.advertiser_id, input.adgroup_id, input.operation_status)
    )
    _output = staticmethod(AdvertisingStatusResult)


class UpdateAdStatusOperation(_AdvertisingMutation[UpdateAdStatusInput, AdvertisingStatusResult]):
    """Set an ad status."""

    _definition = UPDATE_AD_STATUS_DEFINITION
    _resource = "ad"
    _empty = staticmethod(AdvertisingStatusResult)
    _request = staticmethod(
        lambda input: _update_status("ad", input.advertiser_id, input.ad_id, input.operation_status)
    )
    _output = staticmethod(AdvertisingStatusResult)


class ListAdgroupsOperation(_AdvertisingQuery[ListAdgroupsInput, AdgroupsPage]):
    """Read one page of ad groups."""

    _definition = LIST_ADGROUPS_DEFINITION
    _resource = "adgroup"
    _empty = staticmethod(AdgroupsPage)
    _output = staticmethod(AdgroupsPage)


class ListAdsOperation(_AdvertisingQuery[ListAdsInput, AdsPage]):
    """Read one page of ads."""

    _definition = LIST_ADS_DEFINITION
    _resource = "ad"
    _empty = staticmethod(AdsPage)
    _output = staticmethod(AdsPage)
