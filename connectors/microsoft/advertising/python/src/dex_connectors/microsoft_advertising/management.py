# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Microsoft Advertising Campaign Management operations."""

from __future__ import annotations

import json
import math
from collections.abc import Callable
from datetime import datetime
from typing import Generic, TypeVar, cast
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

from ._generated import definitions as contracts
from ._generated import models
from .client import ALL_CAMPAIGN_TYPES, Client, Exchange
from .operations import _decode_page, valid_advertising_id

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Document = dict[str, object]
_ROOT = "/CampaignManagement/v13/"
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_WRITE_STATUSES = {"Active", "Paused"}
_MATCH_TYPES = {"Broad", "Phrase", "Exact"}
_AUTH = "Microsoft Advertising connection needs authorization"
_CHECKPOINT = "Microsoft Advertising dispatch checkpoint is unavailable"


class _Operation(Generic[_Input, _Output]):
    operation: str
    output: type[_Output]
    collection: str

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Microsoft Advertising client is required")
        self.client = client

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "microsoft-advertising", self.operation, message)

    async def _request(
        self, call: Call, method: str, suffix: str, account_id: str, payload: object
    ) -> Exchange:
        return await self.client._request(call, method, _ROOT + self.collection + suffix, account_id, payload)


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self.contract

    def _branch(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self.output(), Receipt(), self._failure(kind, message))

    def _defect(self) -> QueryAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, "Microsoft Advertising query input is invalid")

    def _decision(self, exchange: Exchange) -> QueryAttempt[_Output] | None:
        if exchange.error == "credential":
            return self._branch("defect", FailureKind.AUTHENTICATION, _AUTH)
        if _should_retry(exchange):
            return QueryAttempt.retry(
                self._failure(
                    _failure_kind(exchange), "Microsoft Advertising query is temporarily unavailable"
                ),
                exchange.retry_after,
            )
        if exchange.status != 200:
            return self._branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Microsoft Advertising rejected HTTP {exchange.status}",
            )
        return None

    def _invalid(self) -> QueryAttempt[_Output]:
        return self._branch(
            "invalidResponse", FailureKind.PROTOCOL, "Microsoft Advertising returned invalid data"
        )

    async def _list(
        self, call: Call, account_id: str, suffix: str, payload: object, decode: Callable[[bytes], _Output]
    ) -> QueryAttempt[_Output]:
        exchange = await self._request(call, "POST", suffix, account_id, payload)
        decision = self._decision(exchange)
        if decision is not None:
            return decision
        try:
            value = decode(exchange.body)
        except (ValueError, RecursionError):
            return self._invalid()
        return QueryAttempt.branch_result("listed", value, Receipt())

    async def _get(
        self,
        call: Call,
        account_id: str,
        payload: object,
        identity: str,
        decode: Callable[[bytes], tuple[_Output, ...]],
    ) -> QueryAttempt[_Output]:
        exchange = await self._request(call, "POST", "/QueryByIds", account_id, payload)
        decision = self._decision(exchange)
        if decision is not None:
            return decision
        try:
            rows = () if _entities(exchange.body, self.collection) == [None] else decode(exchange.body)
        except (ValueError, RecursionError):
            return self._invalid()
        if not rows:
            if self.collection == "Campaigns":
                return self._branch(
                    "notFound", FailureKind.NOT_FOUND, "Microsoft Advertising did not find the campaign"
                )
            return QueryAttempt.branch_result("notFound", self.output(), Receipt())
        if len(rows) != 1 or getattr(rows[0], "id", None) != identity:
            return self._invalid()
        return QueryAttempt.branch_result("found", rows[0], Receipt())


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Use the stable call identity across attempts."""
        return IdempotencyKey(call_id)

    def _branch(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self.output(), Receipt(), self._failure(kind, message))

    def _defect(self) -> MutationAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, "Microsoft Advertising write input is invalid")

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    async def _write(
        self,
        call: Call,
        account_id: str,
        method: str,
        payload: object,
        value: _Output,
        branch: str,
    ) -> MutationAttempt[_Output]:
        exchange = await self._request(call, method, "", account_id, payload)
        if exchange.error == "credential":
            return self._branch("defect", FailureKind.AUTHENTICATION, _AUTH)
        if _should_retry(exchange):
            return self._retry(
                _failure_kind(exchange),
                "Microsoft Advertising write is temporarily unavailable",
                exchange.retry_after,
            )
        if exchange.status not in (200, 204):
            if not _definite_refusal(exchange):
                return self._retry(_failure_kind(exchange), "Microsoft Advertising write outcome is unknown")
            return self._branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Microsoft Advertising rejected HTTP {exchange.status}",
            )
        if exchange.status == 200:
            try:
                if _partial_errors(_response(exchange.body)):
                    raise ValueError("Microsoft Advertising write returned partial errors")
            except (ValueError, RecursionError):
                return self._retry(
                    FailureKind.PROTOCOL, "Microsoft Advertising write response is unconfirmed"
                )
        return MutationAttempt.branch_result(branch, value, Receipt())


class _LimitedCreate(_Mutation[_Input, _Output]):
    identity_field: str
    result: Callable[[str], _Output]

    async def _create(
        self, call: Call, account_id: str, payload: object, readback: Callable[[str], object]
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self._branch("defect", FailureKind.LOCAL_DEFECT, _CHECKPOINT)
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.LOCAL_DEFECT, _CHECKPOINT)
        identity = decision.marker.provider_id if decision.marker else ""
        if identity and await self._confirmed(call, account_id, identity, readback(identity)):
            return self._created(identity)
        if decision.kind not in (DecisionKind.SEND_ALLOWED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
            return self._uncertain(FailureKind.AVAILABILITY, "Microsoft Advertising creation is unconfirmed")
        prior = decision.prior_send_upper_bound

        async def send(_: datetime) -> Exchange:
            return await self._request(call, "POST", "", account_id, payload)

        try:
            exchange = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._retry(FailureKind.TRANSPORT, "Microsoft Advertising dispatch could not start")
        if exchange.status in (429, 503):
            if not await _record_resend(fence):
                return self._retry(FailureKind.TRANSPORT, _CHECKPOINT)
            return self._retry(
                _failure_kind(exchange),
                "Microsoft Advertising temporarily refused creation",
                exchange.retry_after,
            )
        if exchange.error == "credential":
            if prior or exchange.status:
                return self._retry(
                    FailureKind.AUTHENTICATION, "Microsoft Advertising creation is unconfirmed"
                )
            if not await _record_resend(fence):
                return self._retry(FailureKind.TRANSPORT, _CHECKPOINT)
            return self._branch("defect", FailureKind.AUTHENTICATION, _AUTH)
        if _should_retry(exchange):
            return self._retry(
                FailureKind.AVAILABILITY,
                "Microsoft Advertising creation outcome is unknown",
                exchange.retry_after,
            )
        if exchange.status != 200:
            if prior or not _definite_refusal(exchange):
                return self._retry(
                    FailureKind.PROVIDER_REJECTION, "Microsoft Advertising creation is unconfirmed"
                )
            if not await _record_resend(fence):
                return self._retry(FailureKind.TRANSPORT, _CHECKPOINT)
            return self._branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Microsoft Advertising rejected HTTP {exchange.status}",
            )
        try:
            body = _response(exchange.body)
            ids = _optional_array(body, self.identity_field)
            if any(item is not None and not isinstance(item, str) for item in ids):
                raise ValueError("Microsoft Advertising response contains invalid IDs")
            identity = cast(str, ids[0]) if len(ids) == 1 and valid_advertising_id(ids[0]) else ""
            errors = _partial_errors(body)
        except (ValueError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "Microsoft Advertising creation response is incomplete")
        if errors:
            if prior or identity:
                return self._retry(
                    FailureKind.PROTOCOL, "Microsoft Advertising creation response is contradictory"
                )
            if not await _record_resend(fence):
                return self._retry(FailureKind.TRANSPORT, _CHECKPOINT)
            return self._branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Microsoft Advertising rejected creation"
            )
        if not identity:
            return self._retry(FailureKind.PROTOCOL, "Microsoft Advertising creation response is incomplete")
        try:
            await fence.record_provider_id(identity)
        except (CheckpointError, DispatchNotAllowedError):
            return self._uncertain(FailureKind.LOCAL_DEFECT, "Created identity could not be checkpointed")
        return self._created(identity)

    async def _confirmed(self, call: Call, account_id: str, identity: str, payload: object) -> bool:
        exchange = await self._request(call, "POST", "/QueryByIds", account_id, payload)
        if exchange.error or exchange.status != 200:
            return False
        try:
            rows = _entities(exchange.body, self.collection)
        except (ValueError, RecursionError):
            return False
        return len(rows) == 1 and isinstance(rows[0], dict) and rows[0].get("Id") == identity

    def _created(self, identity: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result("created", self.result(identity), Receipt())

    def _uncertain(self, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(self.output(), self._failure(kind, message), Receipt())


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _should_retry(exchange: Exchange) -> bool:
    return bool(exchange.error) or exchange.status in (408, 429) or exchange.status >= 500


def _failure_kind(exchange: Exchange) -> FailureKind:
    if exchange.status == 429:
        return FailureKind.RATE_LIMIT
    if exchange.status >= 500:
        return FailureKind.AVAILABILITY
    return FailureKind.TRANSPORT


def _response(body: bytes) -> _Document:
    value = json.loads(body)
    if value is None:
        return {}
    return _document(value)


def _document(value: object) -> _Document:
    if not isinstance(value, dict):
        raise ValueError("Microsoft Advertising response object is invalid")
    return cast(_Document, value)


def _optional_array(body: _Document, field: str) -> list[object]:
    value = body.get(field)
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError("Microsoft Advertising response array is invalid")
    return value


def _partial_errors(body: _Document) -> list[object]:
    return _optional_array(body, "PartialErrors")


def _definite_refusal(exchange: Exchange) -> bool:
    if exchange.error or exchange.status not in _REFUSAL_STATUSES:
        return False
    try:
        body = _response(exchange.body)
        return bool(_optional_array(body, "Errors")) or body.get("Error") is not None
    except (ValueError, RecursionError):
        return False


def _entities(body: bytes, collection: str) -> list[object]:
    rows = _response(body).get(collection)
    if not isinstance(rows, list):
        raise ValueError("Microsoft Advertising collection is missing")
    return rows


def _text(row: _Document, field: str) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value:
        raise ValueError("Microsoft Advertising response field is missing")
    return value


def _identity(row: _Document) -> str:
    identity = _text(row, "Id")
    if not valid_advertising_id(identity):
        raise ValueError("Microsoft Advertising response ID is invalid")
    return identity


def _ads(body: bytes) -> tuple[models.AdSummary, ...]:
    items = []
    for entry in _entities(body, "Ads"):
        row = _document(entry)
        status = _text(row, "Status")
        urls = _optional_array(row, "FinalUrls")
        if (
            status not in {"Active", "Paused", "Deleted"}
            or not urls
            or not _valid_url(urls[0])
            or any(url is not None and not isinstance(url, str) for url in urls)
        ):
            raise ValueError("Microsoft Advertising ad is invalid")
        items.append(models.AdSummary(_identity(row), status, cast(str, urls[0])))
    return tuple(items)


def _ad_groups(body: bytes) -> tuple[models.AdGroupSummary, ...]:
    items = []
    for entry in _entities(body, "AdGroups"):
        row = _document(entry)
        status = _text(row, "Status")
        if status not in {"Active", "Paused", "Expired"}:
            raise ValueError("Microsoft Advertising ad group status is invalid")
        items.append(models.AdGroupSummary(_identity(row), _text(row, "Name"), status))
    return tuple(items)


def _keywords(body: bytes) -> tuple[models.KeywordSummary, ...]:
    items = []
    for entry in _entities(body, "Keywords"):
        row = _document(entry)
        status, match_type = _text(row, "Status"), _text(row, "MatchType")
        if status not in {"Active", "Paused", "Deleted"} or match_type not in _MATCH_TYPES:
            raise ValueError("Microsoft Advertising keyword metadata is invalid")
        items.append(models.KeywordSummary(_identity(row), _text(row, "Text"), match_type, status))
    return tuple(items)


def _campaigns(body: bytes) -> tuple[models.CampaignSummary, ...]:
    return _decode_page(body).campaigns


def _bounded_text(value: str, length: int) -> bool:
    try:
        return isinstance(value, str) and len(value.encode()) <= length
    except UnicodeEncodeError:
        return False


def _trimmed_text(value: str, length: int) -> bool:
    return _bounded_text(value, length) and bool(value) and value.strip() == value


def _positive(value: float) -> bool:
    try:
        return type(value) in (int, float) and value > 0 and math.isfinite(value)
    except OverflowError:
        return False


def _valid_url(value: object) -> bool:
    if (
        not isinstance(value, str)
        or not _bounded_text(value, 2048)
        or any(ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        return False
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.hostname)
            and not any(char.isspace() for char in parsed.netloc)
        )
    except ValueError:
        return False


def _valid_copy(lines: tuple[str, ...] | None, minimum: int, maximum: int) -> bool:
    return (
        lines is not None
        and minimum <= len(lines) <= maximum
        and all(_trimmed_text(line, 1000) and "\r" not in line and "\n" not in line for line in lines)
        and len(set(lines)) == len(lines)
    )


def _asset_links(lines: tuple[str, ...]) -> list[dict[str, object]]:
    return [{"Asset": {"Type": "TextAsset", "Text": line}} for line in lines]


class ListAdsOperation(_Query[models.ListAdsInput, models.AdsPage]):
    """List responsive search ads in one ad group."""

    operation = "listAds"
    contract = contracts.LIST_ADS_DEFINITION
    output = models.AdsPage
    collection = "Ads"

    async def invoke(self, call: Call, input: models.ListAdsInput) -> QueryAttempt[models.AdsPage]:
        """List responsive search ads in one ad group."""
        if not (valid_advertising_id(input.account_id) and valid_advertising_id(input.ad_group_id)):
            return self._defect()
        payload = {"AdGroupId": input.ad_group_id, "AdTypes": ["ResponsiveSearch"]}
        return await self._list(
            call, input.account_id, "/QueryByAdGroupId", payload, lambda body: models.AdsPage(_ads(body))
        )


class GetAdOperation(_Query[models.GetAdInput, models.AdSummary]):
    """Read one responsive search ad by ID."""

    operation = "getAd"
    contract = contracts.GET_AD_DEFINITION
    output = models.AdSummary
    collection = "Ads"

    async def invoke(self, call: Call, input: models.GetAdInput) -> QueryAttempt[models.AdSummary]:
        """Read one responsive search ad by ID."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.ad_group_id)
            and valid_advertising_id(input.ad_id)
        ):
            return self._defect()
        payload = {"AdGroupId": input.ad_group_id, "AdIds": [input.ad_id], "AdTypes": ["ResponsiveSearch"]}
        return await self._get(call, input.account_id, payload, input.ad_id, _ads)


class CreateResponsiveSearchAdOperation(
    _LimitedCreate[models.CreateResponsiveSearchAdInput, models.AdMutationResult]
):
    """Create one paused responsive search ad."""

    operation = "createResponsiveSearchAd"
    contract = contracts.CREATE_RESPONSIVE_SEARCH_AD_DEFINITION
    output = models.AdMutationResult
    collection = "Ads"
    identity_field = "AdIds"
    result = models.AdMutationResult

    async def invoke(
        self, call: Call, input: models.CreateResponsiveSearchAdInput
    ) -> MutationAttempt[models.AdMutationResult]:
        """Create one paused responsive search ad."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.ad_group_id)
            and _valid_url(input.final_url)
            and _valid_copy(input.headlines, 3, 15)
            and _valid_copy(input.descriptions, 2, 4)
        ):
            return self._defect()
        entity: dict[str, object] = {
            "Type": "ResponsiveSearch",
            "Status": "Paused",
            "FinalUrls": [input.final_url],
            "Headlines": _asset_links(input.headlines),
            "Descriptions": _asset_links(input.descriptions),
        }
        payload = {"AdGroupId": input.ad_group_id, "Ads": [entity]}
        return await self._create(
            call,
            input.account_id,
            payload,
            lambda identity: {
                "AdGroupId": input.ad_group_id,
                "AdIds": [identity],
                "AdTypes": ["ResponsiveSearch"],
            },
        )


class UpdateAdOperation(_Mutation[models.UpdateAdInput, models.AdMutationResult]):
    """Replace an ad's serving status."""

    operation = "updateAd"
    contract = contracts.UPDATE_AD_DEFINITION
    output = models.AdMutationResult
    collection = "Ads"

    async def invoke(
        self, call: Call, input: models.UpdateAdInput
    ) -> MutationAttempt[models.AdMutationResult]:
        """Replace an ad's serving status."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.ad_group_id)
            and valid_advertising_id(input.ad_id)
            and input.status in _WRITE_STATUSES
        ):
            return self._defect()
        entity = {"Id": input.ad_id, "Type": "ResponsiveSearch", "Status": input.status}
        payload = {"AdGroupId": input.ad_group_id, "Ads": [entity]}
        return await self._write(
            call, input.account_id, "PUT", payload, models.AdMutationResult(input.ad_id), "updated"
        )


class DeleteAdOperation(_Mutation[models.DeleteAdInput, models.AdMutationResult]):
    """Delete one ad by ID."""

    operation = "deleteAd"
    contract = contracts.DELETE_AD_DEFINITION
    output = models.AdMutationResult
    collection = "Ads"

    async def invoke(
        self, call: Call, input: models.DeleteAdInput
    ) -> MutationAttempt[models.AdMutationResult]:
        """Delete one ad by ID."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.ad_group_id)
            and valid_advertising_id(input.ad_id)
        ):
            return self._defect()
        payload = {"AdGroupId": input.ad_group_id, "AdIds": [input.ad_id]}
        return await self._write(
            call, input.account_id, "DELETE", payload, models.AdMutationResult(input.ad_id), "deleted"
        )


class ListKeywordsOperation(_Query[models.ListKeywordsInput, models.KeywordsPage]):
    """List keywords in one ad group."""

    operation = "listKeywords"
    contract = contracts.LIST_KEYWORDS_DEFINITION
    output = models.KeywordsPage
    collection = "Keywords"

    async def invoke(self, call: Call, input: models.ListKeywordsInput) -> QueryAttempt[models.KeywordsPage]:
        """List keywords in one ad group."""
        if not (valid_advertising_id(input.account_id) and valid_advertising_id(input.ad_group_id)):
            return self._defect()
        payload = {"AdGroupId": input.ad_group_id}
        return await self._list(
            call,
            input.account_id,
            "/QueryByAdGroupId",
            payload,
            lambda body: models.KeywordsPage(_keywords(body)),
        )


class GetKeywordOperation(_Query[models.GetKeywordInput, models.KeywordSummary]):
    """Read one keyword by ID in an ad group."""

    operation = "getKeyword"
    contract = contracts.GET_KEYWORD_DEFINITION
    output = models.KeywordSummary
    collection = "Keywords"

    async def invoke(self, call: Call, input: models.GetKeywordInput) -> QueryAttempt[models.KeywordSummary]:
        """Read one keyword by ID in an ad group."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.ad_group_id)
            and valid_advertising_id(input.keyword_id)
        ):
            return self._defect()
        payload = {"AdGroupId": input.ad_group_id, "KeywordIds": [input.keyword_id]}
        return await self._get(call, input.account_id, payload, input.keyword_id, _keywords)


class CreateKeywordOperation(_LimitedCreate[models.CreateKeywordInput, models.KeywordMutationResult]):
    """Create one paused keyword in an ad group."""

    operation = "createKeyword"
    contract = contracts.CREATE_KEYWORD_DEFINITION
    output = models.KeywordMutationResult
    collection = "Keywords"
    identity_field = "KeywordIds"
    result = models.KeywordMutationResult

    async def invoke(
        self, call: Call, input: models.CreateKeywordInput
    ) -> MutationAttempt[models.KeywordMutationResult]:
        """Create one paused keyword in an ad group."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.ad_group_id)
            and _trimmed_text(input.text, 100)
            and input.match_type in _MATCH_TYPES
            and (input.bid is None or _positive(input.bid))
        ):
            return self._defect()
        entity: dict[str, object] = {"Text": input.text, "MatchType": input.match_type, "Status": "Paused"}
        if input.bid is not None:
            entity["Bid"] = {"Amount": input.bid}
        payload = {"AdGroupId": input.ad_group_id, "Keywords": [entity]}
        return await self._create(
            call,
            input.account_id,
            payload,
            lambda identity: {"AdGroupId": input.ad_group_id, "KeywordIds": [identity]},
        )


class UpdateKeywordOperation(_Mutation[models.UpdateKeywordInput, models.KeywordMutationResult]):
    """Replace one keyword's status."""

    operation = "updateKeyword"
    contract = contracts.UPDATE_KEYWORD_DEFINITION
    output = models.KeywordMutationResult
    collection = "Keywords"

    async def invoke(
        self, call: Call, input: models.UpdateKeywordInput
    ) -> MutationAttempt[models.KeywordMutationResult]:
        """Replace one keyword's status."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.ad_group_id)
            and valid_advertising_id(input.keyword_id)
            and (bool(input.status) or input.bid is not None)
            and (not input.status or input.status in _WRITE_STATUSES)
            and (input.bid is None or _positive(input.bid))
        ):
            return self._defect()
        entity: dict[str, object] = {"Id": input.keyword_id}
        if input.status:
            entity["Status"] = input.status
        if input.bid is not None:
            entity["Bid"] = {"Amount": input.bid}
        payload = {"AdGroupId": input.ad_group_id, "Keywords": [entity]}
        return await self._write(
            call, input.account_id, "PUT", payload, models.KeywordMutationResult(input.keyword_id), "updated"
        )


class DeleteKeywordOperation(_Mutation[models.DeleteKeywordInput, models.KeywordMutationResult]):
    """Delete one keyword by ID."""

    operation = "deleteKeyword"
    contract = contracts.DELETE_KEYWORD_DEFINITION
    output = models.KeywordMutationResult
    collection = "Keywords"

    async def invoke(
        self, call: Call, input: models.DeleteKeywordInput
    ) -> MutationAttempt[models.KeywordMutationResult]:
        """Delete one keyword by ID."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.ad_group_id)
            and valid_advertising_id(input.keyword_id)
        ):
            return self._defect()
        payload = {"AdGroupId": input.ad_group_id, "KeywordIds": [input.keyword_id]}
        return await self._write(
            call,
            input.account_id,
            "DELETE",
            payload,
            models.KeywordMutationResult(input.keyword_id),
            "deleted",
        )


class ListAdGroupsOperation(_Query[models.ListAdGroupsInput, models.AdGroupsPage]):
    """List ad groups in one campaign."""

    operation = "listAdGroups"
    contract = contracts.LIST_AD_GROUPS_DEFINITION
    output = models.AdGroupsPage
    collection = "AdGroups"

    async def invoke(self, call: Call, input: models.ListAdGroupsInput) -> QueryAttempt[models.AdGroupsPage]:
        """List ad groups in one campaign."""
        if not (valid_advertising_id(input.account_id) and valid_advertising_id(input.campaign_id)):
            return self._defect()
        payload = {"CampaignId": input.campaign_id}
        return await self._list(
            call,
            input.account_id,
            "/QueryByCampaignId",
            payload,
            lambda body: models.AdGroupsPage(_ad_groups(body)),
        )


class GetAdGroupOperation(_Query[models.GetAdGroupInput, models.AdGroupSummary]):
    """Read one ad group in a campaign by ID."""

    operation = "getAdGroup"
    contract = contracts.GET_AD_GROUP_DEFINITION
    output = models.AdGroupSummary
    collection = "AdGroups"

    async def invoke(self, call: Call, input: models.GetAdGroupInput) -> QueryAttempt[models.AdGroupSummary]:
        """Read one ad group in a campaign by ID."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.campaign_id)
            and valid_advertising_id(input.ad_group_id)
        ):
            return self._defect()
        payload = {"CampaignId": input.campaign_id, "AdGroupIds": [input.ad_group_id]}
        return await self._get(call, input.account_id, payload, input.ad_group_id, _ad_groups)


class CreateAdGroupOperation(_LimitedCreate[models.CreateAdGroupInput, models.AdGroupMutationResult]):
    """Create a paused ad group with a unique name within its campaign."""

    operation = "createAdGroup"
    contract = contracts.CREATE_AD_GROUP_DEFINITION
    output = models.AdGroupMutationResult
    collection = "AdGroups"
    identity_field = "AdGroupIds"
    result = models.AdGroupMutationResult

    async def invoke(
        self, call: Call, input: models.CreateAdGroupInput
    ) -> MutationAttempt[models.AdGroupMutationResult]:
        """Create a paused ad group with a unique name within its campaign."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.campaign_id)
            and _trimmed_text(input.name, 256)
        ):
            return self._defect()
        entity = {"Name": input.name, "Status": "Paused"}
        payload = {"CampaignId": input.campaign_id, "AdGroups": [entity]}
        return await self._create(
            call,
            input.account_id,
            payload,
            lambda identity: {"CampaignId": input.campaign_id, "AdGroupIds": [identity]},
        )


class UpdateAdGroupOperation(_Mutation[models.UpdateAdGroupInput, models.AdGroupMutationResult]):
    """Replace an ad group's name or status."""

    operation = "updateAdGroup"
    contract = contracts.UPDATE_AD_GROUP_DEFINITION
    output = models.AdGroupMutationResult
    collection = "AdGroups"

    async def invoke(
        self, call: Call, input: models.UpdateAdGroupInput
    ) -> MutationAttempt[models.AdGroupMutationResult]:
        """Replace an ad group's name or status."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.campaign_id)
            and valid_advertising_id(input.ad_group_id)
            and _bounded_text(input.name, 256)
            and (bool(input.name) or bool(input.status))
            and (not input.status or input.status in _WRITE_STATUSES)
        ):
            return self._defect()
        entity: dict[str, object] = {"Id": input.ad_group_id}
        if input.name:
            entity["Name"] = input.name
        if input.status:
            entity["Status"] = input.status
        payload = {"CampaignId": input.campaign_id, "AdGroups": [entity]}
        return await self._write(
            call, input.account_id, "PUT", payload, models.AdGroupMutationResult(input.ad_group_id), "updated"
        )


class DeleteAdGroupOperation(_Mutation[models.DeleteAdGroupInput, models.AdGroupMutationResult]):
    """Delete one ad group in its campaign."""

    operation = "deleteAdGroup"
    contract = contracts.DELETE_AD_GROUP_DEFINITION
    output = models.AdGroupMutationResult
    collection = "AdGroups"

    async def invoke(
        self, call: Call, input: models.DeleteAdGroupInput
    ) -> MutationAttempt[models.AdGroupMutationResult]:
        """Delete one ad group in its campaign."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.campaign_id)
            and valid_advertising_id(input.ad_group_id)
        ):
            return self._defect()
        payload = {"CampaignId": input.campaign_id, "AdGroupIds": [input.ad_group_id]}
        return await self._write(
            call,
            input.account_id,
            "DELETE",
            payload,
            models.AdGroupMutationResult(input.ad_group_id),
            "deleted",
        )


class GetCampaignOperation(_Query[models.GetCampaignInput, models.CampaignSummary]):
    """Read one campaign by ID in an account."""

    operation = "getCampaign"
    contract = contracts.GET_CAMPAIGN_DEFINITION
    output = models.CampaignSummary
    collection = "Campaigns"

    async def invoke(
        self, call: Call, input: models.GetCampaignInput
    ) -> QueryAttempt[models.CampaignSummary]:
        """Read one campaign by ID in an account."""
        if not (valid_advertising_id(input.account_id) and valid_advertising_id(input.campaign_id)):
            return self._defect()
        payload = {
            "AccountId": input.account_id,
            "CampaignIds": [input.campaign_id],
            "CampaignType": ALL_CAMPAIGN_TYPES,
        }
        return await self._get(call, input.account_id, payload, input.campaign_id, _campaigns)


class CreateCampaignOperation(_LimitedCreate[models.CreateCampaignInput, models.CampaignMutationResult]):
    """Create one paused search campaign with its daily budget."""

    operation = "createCampaign"
    contract = contracts.CREATE_CAMPAIGN_DEFINITION
    output = models.CampaignMutationResult
    collection = "Campaigns"
    identity_field = "CampaignIds"
    result = models.CampaignMutationResult

    async def invoke(
        self, call: Call, input: models.CreateCampaignInput
    ) -> MutationAttempt[models.CampaignMutationResult]:
        """Create one paused search campaign with its daily budget."""
        if not (
            valid_advertising_id(input.account_id)
            and _trimmed_text(input.name, 128)
            and _positive(input.daily_budget)
            and bool(input.time_zone)
            and _bounded_text(input.time_zone, 100)
        ):
            return self._defect()
        entity: dict[str, object] = {
            "Name": input.name,
            "CampaignType": "Search",
            "BudgetType": "DailyBudgetStandard",
            "DailyBudget": input.daily_budget,
            "TimeZone": input.time_zone,
            "Status": "Paused",
        }
        payload = {"AccountId": input.account_id, "Campaigns": [entity]}
        return await self._create(
            call,
            input.account_id,
            payload,
            lambda identity: {
                "AccountId": input.account_id,
                "CampaignIds": [identity],
                "CampaignType": ALL_CAMPAIGN_TYPES,
            },
        )


class UpdateCampaignOperation(_Mutation[models.UpdateCampaignInput, models.CampaignMutationResult]):
    """Set a campaign name, status, or daily budget."""

    operation = "updateCampaign"
    contract = contracts.UPDATE_CAMPAIGN_DEFINITION
    output = models.CampaignMutationResult
    collection = "Campaigns"

    async def invoke(
        self, call: Call, input: models.UpdateCampaignInput
    ) -> MutationAttempt[models.CampaignMutationResult]:
        """Set a campaign name, status, or daily budget."""
        if not (
            valid_advertising_id(input.account_id)
            and valid_advertising_id(input.campaign_id)
            and _bounded_text(input.name, 128)
            and (bool(input.name) or bool(input.status) or input.daily_budget is not None)
            and (not input.status or input.status in _WRITE_STATUSES)
            and (input.daily_budget is None or _positive(input.daily_budget))
        ):
            return self._defect()
        entity: dict[str, object] = {"Id": input.campaign_id}
        if input.name:
            entity["Name"] = input.name
        if input.status:
            entity["Status"] = input.status
        if input.daily_budget is not None:
            entity["DailyBudget"] = input.daily_budget
        payload = {"AccountId": input.account_id, "Campaigns": [entity]}
        return await self._write(
            call,
            input.account_id,
            "PUT",
            payload,
            models.CampaignMutationResult(input.campaign_id),
            "updated",
        )


class DeleteCampaignOperation(_Mutation[models.DeleteCampaignInput, models.CampaignMutationResult]):
    """Delete one campaign by ID."""

    operation = "deleteCampaign"
    contract = contracts.DELETE_CAMPAIGN_DEFINITION
    output = models.CampaignMutationResult
    collection = "Campaigns"

    async def invoke(
        self, call: Call, input: models.DeleteCampaignInput
    ) -> MutationAttempt[models.CampaignMutationResult]:
        """Delete one campaign by ID."""
        if not (valid_advertising_id(input.account_id) and valid_advertising_id(input.campaign_id)):
            return self._defect()
        payload = {"AccountId": input.account_id, "CampaignIds": [input.campaign_id]}
        return await self._write(
            call,
            input.account_id,
            "DELETE",
            payload,
            models.CampaignMutationResult(input.campaign_id),
            "deleted",
        )
