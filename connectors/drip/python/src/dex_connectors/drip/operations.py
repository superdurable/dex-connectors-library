# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Drip campaign and subscriber operations with Go-compatible retries."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import datetime
from typing import Any, TypeVar
from urllib.parse import quote, urlencode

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

from . import client as transport
from ._generated import definitions
from .models import (
    CampaignIdentityInput,
    CampaignMetadata,
    CampaignsPage,
    CampaignState,
    CampaignSubscription,
    CampaignSubscriptionsPage,
    DeletedSubscriber,
    DeleteSubscriberInput,
    ListCampaignsInput,
    ListCampaignSubscribersInput,
    ListSubscribersInput,
    SubscriberCampaignIdentityInput,
    SubscriberIdentityInput,
    SubscriberMetadata,
    SubscribersPage,
    SubscribeToCampaignInput,
    UpsertSubscriberInput,
)

Output = TypeVar("Output")
_CAMPAIGN_STATUS = ("", "draft", "active", "paused")
_SUBSCRIBER_STATUS = ("", "all", "active", "unsubscribed", "active_or_unsubscribed", "undeliverable")
_DIRECTION = ("", "asc", "desc")


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: transport.Client) -> None:
        """Bind the Drip client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: transport.Client) -> None:
        """Bind the Drip client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the stable Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))


class ListCampaignsOperation(_Query):
    """Read one page of email series campaigns."""

    _definition = definitions.LIST_CAMPAIGNS_DEFINITION

    async def invoke(self, call: Call, input: ListCampaignsInput) -> QueryAttempt[CampaignsPage]:
        """Validate and read the selected campaign page."""
        name = "listCampaigns"
        empty = CampaignsPage()
        if (
            not _valid_id(input.account_id)
            or not _nonnegative(input.page)
            or input.status not in _CAMPAIGN_STATUS
            or input.sort not in ("", "created_at", "name")
            or input.direction not in _DIRECTION
        ):
            return _query_defect(name, empty)
        path = _with_query(
            f"/{input.account_id}/campaigns",
            page=input.page or 1,
            status=input.status,
            sort=input.sort,
            direction=input.direction,
        )
        return await _query(self._client, call, name, path, empty, "listed", _campaigns_page)


class GetCampaignOperation(_Query):
    """Read a single email series campaign."""

    _definition = definitions.GET_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: CampaignIdentityInput) -> QueryAttempt[CampaignMetadata]:
        """Read the campaign's identity, name, and current state."""
        name = "getCampaign"
        if not _valid_campaign_identity(input):
            return _query_defect(name, CampaignMetadata())
        return await _query(
            self._client,
            call,
            name,
            _campaign_path(input.account_id, input.campaign_id),
            CampaignMetadata(),
            "found",
            _single_campaign,
            not_found=True,
        )


class ActivateCampaignOperation(_Mutation):
    """Ensure the requested campaign is active."""

    _definition = definitions.ACTIVATE_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: CampaignIdentityInput) -> MutationAttempt[CampaignState]:
        """Activate or confirm an already-active campaign."""
        return await _change_campaign(self._client, call, input, "activate", "active")


class PauseCampaignOperation(_Mutation):
    """Ensure the requested campaign is paused."""

    _definition = definitions.PAUSE_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: CampaignIdentityInput) -> MutationAttempt[CampaignState]:
        """Pause or confirm an already-paused campaign."""
        return await _change_campaign(self._client, call, input, "pause", "paused")


class ListCampaignSubscribersOperation(_Query):
    """Read one page of subscriber summaries in an email series."""

    _definition = definitions.LIST_CAMPAIGN_SUBSCRIBERS_DEFINITION

    async def invoke(self, call: Call, input: ListCampaignSubscribersInput) -> QueryAttempt[SubscribersPage]:
        """Read the selected campaign subscriber page."""
        name = "listCampaignSubscribers"
        empty = SubscribersPage()
        if (
            not _valid_id(input.account_id)
            or not _valid_id(input.campaign_id)
            or not _nonnegative(input.page)
            or not 0 <= input.per_page <= 1000
            or input.status not in ("", "active", "unsubscribed", "removed")
            or input.direction not in _DIRECTION
        ):
            return _query_defect(name, empty)
        path = _with_query(
            _campaign_path(input.account_id, input.campaign_id) + "/subscribers",
            page=input.page,
            per_page=input.per_page,
            status=input.status,
            direction=input.direction,
        )
        return await _query(self._client, call, name, path, empty, "listed", _subscribers_page)


class ListSubscriberCampaignSubscriptionsOperation(_Query):
    """Read one subscriber's email series memberships."""

    _definition = definitions.LIST_SUBSCRIBER_CAMPAIGN_SUBSCRIPTIONS_DEFINITION

    async def invoke(
        self, call: Call, input: SubscriberIdentityInput
    ) -> QueryAttempt[CampaignSubscriptionsPage]:
        """Read the memberships and pagination metadata."""
        name = "listSubscriberCampaignSubscriptions"
        empty = CampaignSubscriptionsPage()
        if not _valid_id(input.account_id) or not _valid_subscriber(input.subscriber_id_or_email):
            return _query_defect(name, empty)
        path = _subscriber_path(input.account_id, input.subscriber_id_or_email) + "/campaign_subscriptions"
        return await _query(self._client, call, name, path, empty, "listed", _subscriptions_page)


class SubscribeToCampaignOperation(_Mutation):
    """Subscribe one email address with bounded write attempts."""

    _definition = definitions.SUBSCRIBE_TO_CAMPAIGN_DEFINITION

    async def invoke(
        self, call: Call, input: SubscribeToCampaignInput
    ) -> MutationAttempt[SubscriberMetadata]:
        """Subscribe the email, checking membership before resending an ambiguous write."""
        name = "subscribeToCampaign"
        empty = SubscriberMetadata()
        if (
            not _valid_id(input.account_id)
            or not _valid_id(input.campaign_id)
            or not _valid_email(input.email)
        ):
            return _mutation_branch(name, "defect", empty, FailureKind.VALIDATION)
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _mutation_branch(name, "defect", empty, FailureKind.LOCAL_DEFECT)
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _mutation_retry(name, FailureKind.AVAILABILITY)
        prior_sends = decision.prior_send_upper_bound
        if prior_sends:
            read_back = await _check_subscription(self._client, call, input)
            if read_back is not None:
                return read_back
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _subscription_uncertain()
        path = _campaign_path(input.account_id, input.campaign_id) + "/subscribers"

        async def send(_: datetime) -> transport._Exchange:
            return await self._client._send(call, "POST", path, {"subscribers": [{"email": input.email}]})

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return _mutation_retry(name, FailureKind.AVAILABILITY)
        status, error, delay = response.status, response.error, response.retry_after
        if error == "credential" and prior_sends:
            return _mutation_retry(name, FailureKind.AUTHENTICATION)
        refused = not error and _definite_refusal(response) and not prior_sends
        if error == "credential" or status in (429, 503) or refused:
            try:
                await fence.record_can_resend()
            except CheckpointError:
                return _mutation_retry(name, FailureKind.AVAILABILITY)
        if error == "credential":
            return _mutation_branch(name, "defect", empty, FailureKind.AUTHENTICATION)
        if status == 429:
            return _mutation_retry(name, FailureKind.RATE_LIMIT, delay)
        if error or status == 408 or status >= 500:
            return _mutation_retry(name, FailureKind.AVAILABILITY, delay)
        if status not in (200, 201):
            if refused:
                return _mutation_branch(name, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
            if prior_sends + 1 >= call.max_sends:
                return _subscription_uncertain()
            return _mutation_retry(name, FailureKind.AVAILABILITY, delay)
        try:
            subscriber = _single_subscriber(json.loads(response.body))
            if subscriber.email != input.email:
                raise ValueError("unexpected subscriber")
        except (TypeError, ValueError):
            return _mutation_retry(name, FailureKind.PROTOCOL)
        return MutationAttempt.branch_result("subscribed", subscriber, Receipt())


class RemoveSubscriberFromCampaignOperation(_Mutation):
    """Remove one subscriber from an email series campaign."""

    _definition = definitions.REMOVE_SUBSCRIBER_FROM_CAMPAIGN_DEFINITION

    async def invoke(
        self, call: Call, input: SubscriberCampaignIdentityInput
    ) -> MutationAttempt[SubscriberMetadata]:
        """Remove the campaign membership and return subscriber metadata."""
        name = "removeSubscriberFromCampaign"
        empty = SubscriberMetadata()
        if (
            not _valid_id(input.account_id)
            or not _valid_id(input.campaign_id)
            or not _valid_subscriber(input.subscriber_id_or_email)
        ):
            return _mutation_branch(name, "defect", empty, FailureKind.VALIDATION)
        path = _with_query(
            _subscriber_path(input.account_id, input.subscriber_id_or_email) + "/remove",
            campaign_id=input.campaign_id,
        )
        return await _write(
            self._client, call, name, "POST", path, None, empty, "removed", _decode_single_subscriber
        )


class UnsubscribeSubscriberFromAllOperation(_Mutation):
    """Ensure one subscriber is unsubscribed from all mailings."""

    _definition = definitions.UNSUBSCRIBE_SUBSCRIBER_FROM_ALL_DEFINITION

    async def invoke(self, call: Call, input: SubscriberIdentityInput) -> MutationAttempt[SubscriberMetadata]:
        """Send the unsubscribe request and return subscriber metadata."""
        name = "unsubscribeSubscriberFromAll"
        empty = SubscriberMetadata()
        if not _valid_id(input.account_id) or not _valid_subscriber(input.subscriber_id_or_email):
            return _mutation_branch(name, "defect", empty, FailureKind.VALIDATION)
        path = _subscriber_path(input.account_id, input.subscriber_id_or_email) + "/unsubscribe_all"
        return await _write(
            self._client, call, name, "POST", path, None, empty, "unsubscribed", _decode_single_subscriber
        )


class ListSubscribersOperation(_Query):
    """Read one page of an account's subscribers."""

    _definition = definitions.LIST_SUBSCRIBERS_DEFINITION

    async def invoke(self, call: Call, input: ListSubscribersInput) -> QueryAttempt[SubscribersPage]:
        """Read the selected page with the optional status filter."""
        name = "listSubscribers"
        empty = SubscribersPage()
        if (
            not _valid_id(input.account_id)
            or not _nonnegative(input.page)
            or not 0 <= input.per_page <= 1000
            or input.status not in _SUBSCRIBER_STATUS
        ):
            return _query_defect(name, empty)
        path = _with_query(
            f"/{input.account_id}/subscribers",
            page=input.page or 1,
            per_page=input.per_page or 100,
            status=input.status,
        )
        return await _query(self._client, call, name, path, empty, "listed", _subscribers_page)


class UpsertSubscriberOperation(_Mutation):
    """Create or update one subscriber by email."""

    _definition = definitions.UPSERT_SUBSCRIBER_DEFINITION

    async def invoke(self, call: Call, input: UpsertSubscriberInput) -> MutationAttempt[SubscriberMetadata]:
        """Send the email address and any supplied name fields."""
        name = "upsertSubscriber"
        empty = SubscriberMetadata()
        if (
            not _valid_id(input.account_id)
            or not _valid_email(input.email)
            or not _valid_text_size(input.first_name)
            or not _valid_text_size(input.last_name)
        ):
            return _mutation_branch(name, "defect", empty, FailureKind.VALIDATION)
        person = {"email": input.email}
        if input.first_name:
            person["first_name"] = input.first_name
        if input.last_name:
            person["last_name"] = input.last_name
        return await _write(
            self._client,
            call,
            name,
            "POST",
            f"/{input.account_id}/subscribers",
            {"subscribers": [person]},
            empty,
            "upserted",
            _decode_single_subscriber,
        )


class DeleteSubscriberOperation(_Mutation):
    """Permanently remove one subscriber by ID or email."""

    _definition = definitions.DELETE_SUBSCRIBER_DEFINITION

    async def invoke(self, call: Call, input: DeleteSubscriberInput) -> MutationAttempt[DeletedSubscriber]:
        """Delete the subscriber or confirm it was already absent."""
        name = "deleteSubscriber"
        empty = DeletedSubscriber()
        if not _valid_id(input.account_id) or not _valid_subscriber(input.subscriber_id_or_email):
            return _mutation_branch(name, "defect", empty, FailureKind.VALIDATION)
        return await _write(
            self._client,
            call,
            name,
            "DELETE",
            _subscriber_path(input.account_id, input.subscriber_id_or_email),
            None,
            empty,
            "deleted",
            _deleted,
        )


async def _query(
    client: transport.Client,
    call: Call,
    name: str,
    path: str,
    empty: Output,
    branch: str,
    decode: Callable[[Any], Output],
    *,
    not_found: bool = False,
) -> QueryAttempt[Output]:
    response = await client.get(call, name, path, not_found)
    if isinstance(response, transport._Outcome):
        return response.with_empty(empty)
    try:
        return QueryAttempt.branch_result(branch, decode(response), Receipt())
    except (TypeError, ValueError):
        return transport._invalid(name, empty)


async def _write(
    client: transport.Client,
    call: Call,
    name: str,
    method: str,
    path: str,
    data: dict[str, Any] | None,
    empty: Output,
    branch: str,
    decode: Callable[[bytes], Output],
) -> MutationAttempt[Output]:
    response = await client._send(call, method, path, data)
    status, error, delay = response.status, response.error, response.retry_after
    if error == "credential":
        return _mutation_branch(name, "defect", empty, FailureKind.AUTHENTICATION)
    if error == "request":
        return _mutation_retry(name, FailureKind.TRANSPORT)
    if status == 429:
        return _mutation_retry(name, FailureKind.RATE_LIMIT, delay)
    if status == 408 or status >= 500:
        return _mutation_retry(name, FailureKind.AVAILABILITY, delay)
    if method == "DELETE" and status == 404:
        return MutationAttempt.branch_result(branch, decode(b""), Receipt())
    if status not in (200, 201, 204):
        if not error and _definite_refusal(response):
            return _mutation_branch(name, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        return _mutation_retry(name, FailureKind.AVAILABILITY, delay)
    if error == "too_large":
        return _mutation_retry(name, FailureKind.RESPONSE_TOO_LARGE, delay)
    if error:
        return _mutation_retry(name, FailureKind.TRANSPORT)
    try:
        return MutationAttempt.branch_result(branch, decode(response.body), Receipt())
    except (TypeError, ValueError):
        return _mutation_retry(name, FailureKind.PROTOCOL, delay)


async def _change_campaign(
    client: transport.Client, call: Call, input: CampaignIdentityInput, action: str, target: str
) -> MutationAttempt[CampaignState]:
    name = action + "Campaign"
    empty = CampaignState()
    if not _valid_campaign_identity(input):
        return _mutation_branch(name, "defect", empty, FailureKind.VALIDATION)
    path = _campaign_path(input.account_id, input.campaign_id)
    response = await client._send(call, "POST", f"{path}/{action}")
    status, error, delay = response.status, response.error, response.retry_after
    if error == "credential":
        return _mutation_branch(name, "defect", empty, FailureKind.AUTHENTICATION)
    if status == 429:
        return _mutation_retry(name, FailureKind.RATE_LIMIT, delay)
    if status == 408 or status >= 500:
        return _mutation_retry(name, FailureKind.AVAILABILITY, delay)
    if error:
        return _mutation_retry(name, FailureKind.TRANSPORT)
    if status == 204:
        return MutationAttempt.branch_result(target, CampaignState(input.campaign_id, target), Receipt())
    if status == 422:
        read_back = await client._send(call, "GET", path)
        if _read_unavailable(read_back):
            return _mutation_retry(name, FailureKind.AVAILABILITY, read_back.retry_after)
        if read_back.status == 200:
            try:
                campaign = _single_campaign(json.loads(read_back.body))
            except (TypeError, ValueError):
                campaign = None
            if campaign is not None and campaign.id == input.campaign_id and campaign.status == target:
                return MutationAttempt.branch_result(target, CampaignState(campaign.id, target), Receipt())
    if _definite_refusal(response):
        return _mutation_branch(name, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    return _mutation_retry(name, FailureKind.AVAILABILITY, delay)


async def _check_subscription(
    client: transport.Client, call: Call, input: SubscribeToCampaignInput
) -> MutationAttempt[SubscriberMetadata] | None:
    name = "subscribeToCampaign"
    subscriber = await client._send(call, "GET", _subscriber_path(input.account_id, input.email))
    if _read_unavailable(subscriber):
        return _mutation_retry(name, FailureKind.AVAILABILITY, subscriber.retry_after)
    if subscriber.status == 404:
        return None
    if subscriber.status != 200:
        return _mutation_retry(name, FailureKind.PROTOCOL)
    try:
        profile = _decode_single_subscriber(subscriber.body)
    except (ValueError, TypeError):
        return _mutation_retry(name, FailureKind.PROTOCOL)
    if profile.email != input.email:
        return _mutation_retry(name, FailureKind.PROTOCOL)
    path = _subscriber_path(input.account_id, profile.id) + "/campaign_subscriptions"
    response = await client._send(call, "GET", path)
    if _read_unavailable(response):
        return _mutation_retry(name, FailureKind.AVAILABILITY, response.retry_after)
    if response.status != 200:
        return _mutation_retry(name, FailureKind.PROTOCOL)
    try:
        page = _subscriptions_page(json.loads(response.body))
    except (ValueError, TypeError):
        return _mutation_retry(name, FailureKind.PROTOCOL)
    if page.total_pages > 1:
        return _mutation_retry(name, FailureKind.PROTOCOL)
    # A membership can come from an earlier request or another application.
    return None


def _read_unavailable(response: transport._Exchange) -> bool:
    return bool(response.error) or response.status == 429 or response.status >= 500


def _definite_refusal(response: transport._Exchange) -> bool:
    if response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        document = _record(json.loads(response.body))
    except (TypeError, ValueError):
        return False
    subscribers = document.get("subscribers")
    errors = document.get("errors")
    return (
        (subscribers is None or subscribers == [])
        and isinstance(errors, list)
        and all(error is None or isinstance(error, str) for error in errors)
        and any(isinstance(error, str) and error.strip() for error in errors)
    )


def _campaigns_page(value: Any) -> CampaignsPage:
    document = _record(value)
    return CampaignsPage(
        tuple(_campaign(item) for item in _records(document, "campaigns")), *_pagination(document)
    )


def _subscribers_page(value: Any) -> SubscribersPage:
    document = _record(value)
    return SubscribersPage(
        tuple(_subscriber(item) for item in _records(document, "subscribers")), *_pagination(document)
    )


def _subscriptions_page(value: Any) -> CampaignSubscriptionsPage:
    document = _record(value)
    subscriptions = []
    for item in _records(document, "campaign_subscriptions"):
        campaign_id = _text(item, "campaign_id")
        if not _valid_id(campaign_id):
            raise ValueError("invalid campaign ID")
        subscriptions.append(
            CampaignSubscription(_required_text(item, "id"), campaign_id, _required_text(item, "status"))
        )
    return CampaignSubscriptionsPage(tuple(subscriptions), *_pagination(document))


def _pagination(document: dict[str, Any]) -> tuple[int, int, int]:
    meta = _record(document.get("meta"))
    page = _number(meta, "page")
    if page < 1:
        raise ValueError("invalid page")
    return page, _number(meta, "total_pages"), _number(meta, "total_count")


def _number(document: dict[str, Any], field: str) -> int:
    value = document.get(field)
    if value is None:
        return 0
    if type(value) is not int or not _nonnegative(value):
        raise ValueError("invalid integer")
    return value


def _nonnegative(value: int) -> bool:
    return type(value) is int and 0 <= value < 1 << 63


def _single_campaign(value: Any) -> CampaignMetadata:
    return _campaign(_single(value, "campaigns"))


def _campaign(value: dict[str, Any]) -> CampaignMetadata:
    identifier = _text(value, "id")
    status = _required_text(value, "status")
    if not _valid_id(identifier) or status not in _CAMPAIGN_STATUS:
        raise ValueError("invalid campaign identity")
    return CampaignMetadata(identifier, _required_text(value, "name"), status)


def _decode_single_subscriber(body: bytes) -> SubscriberMetadata:
    return _single_subscriber(json.loads(body))


def _single_subscriber(value: Any) -> SubscriberMetadata:
    return _subscriber(_single(value, "subscribers"))


def _subscriber(value: dict[str, Any]) -> SubscriberMetadata:
    return SubscriberMetadata(
        _required_text(value, "id"),
        _required_text(value, "email"),
        _text(value, "first_name"),
        _text(value, "last_name"),
        _required_text(value, "status"),
    )


def _single(value: Any, field: str) -> dict[str, Any]:
    items = _records(_record(value), field)
    if len(items) != 1:
        raise ValueError("expected one record")
    return items[0]


def _records(value: dict[str, Any], field: str) -> list[dict[str, Any]]:
    entries = value.get(field)
    if not isinstance(entries, list):
        raise ValueError("invalid records")
    return [_record(item) for item in entries]


def _record(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("document is invalid")
    return value


def _required_text(document: dict[str, Any], field: str) -> str:
    text = _text(document, field)
    if not text:
        raise ValueError("required text is missing")
    return text


def _text(document: dict[str, Any], field: str) -> str:
    value = document.get(field)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("invalid text")
    return value


def _deleted(body: bytes) -> DeletedSubscriber:
    if body:
        raise ValueError("expected empty delete response")
    return DeletedSubscriber(True)


def _with_query(path: str, **fields: int | str) -> str:
    query = urlencode(sorted((name, value) for name, value in fields.items() if value))
    return f"{path}?{query}" if query else path


def _campaign_path(account: str, campaign: str) -> str:
    return f"/{account}/campaigns/{campaign}"


def _subscriber_path(account: str, identifier: str) -> str:
    return f"/{account}/subscribers/{quote(identifier, safe='$&+:=@')}"


def _valid_campaign_identity(input: CampaignIdentityInput) -> bool:
    return _valid_id(input.account_id) and _valid_id(input.campaign_id)


def _valid_id(value: object) -> bool:
    if not isinstance(value, str):
        return False
    digits = value.lstrip("0")
    return bool(re.fullmatch(r"[0-9]{1,20}", digits)) and 0 < int(digits) < 1 << 64


def _valid_text_size(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return len(value.encode("utf-8")) <= 512
    except UnicodeEncodeError:
        return False


def _valid_subscriber(value: object) -> bool:
    return isinstance(value, str) and bool(value) and value.strip() == value and _valid_text_size(value)


def _valid_email(value: str) -> bool:
    return _valid_subscriber(value) and "@" in value


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "drip", operation, f"Drip {operation} failed with {kind.value}")


def _query_defect(operation: str, empty: Output) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result("defect", empty, Receipt(), _failure(operation, FailureKind.VALIDATION))


def _mutation_branch(
    operation: str, branch: str, empty: Output, kind: FailureKind
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _mutation_retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), delay)


def _subscription_uncertain() -> MutationAttempt[SubscriberMetadata]:
    return MutationAttempt.uncertain(
        SubscriberMetadata(), _failure("subscribeToCampaign", FailureKind.AVAILABILITY), Receipt()
    )
