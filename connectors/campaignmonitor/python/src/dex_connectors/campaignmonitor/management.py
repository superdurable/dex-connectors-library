# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Campaign Monitor campaign, segment, list, and subscriber operations."""

from __future__ import annotations

import json
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime
from email.errors import HeaderParseError, NonASCIILocalPartDefect
from email.headerregistry import AddressHeader, HeaderRegistry
from typing import Any, TypeVar
from urllib.parse import quote, urlencode, urlsplit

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
from .client import Client, _Exchange
from .models import (
    CampaignIdentity,
    CampaignProfile,
    CampaignsPage,
    CampaignSummary,
    CreateDraftCampaignInput,
    CreateListInput,
    CreateSegmentInput,
    DeleteCampaignInput,
    DeleteListInput,
    DeleteSegmentInput,
    DeleteSubscriberInput,
    GetCampaignSummaryInput,
    GetListInput,
    GetSegmentInput,
    GetSubscriberInput,
    ListCampaignsInput,
    ListIdentity,
    ListProfile,
    ListSegmentsInput,
    ListSubscriberListsInput,
    ListSubscribersInput,
    SegmentIdentity,
    SegmentProfile,
    SegmentRule,
    SegmentRuleGroup,
    SegmentsList,
    SendCampaignInput,
    SendCampaignPreviewInput,
    SubscriberIdentity,
    SubscriberListIdentity,
    SubscriberLists,
    SubscriberProfile,
    SubscribersPage,
    UnscheduleCampaignInput,
    UnsubscribeSubscriberInput,
    UpdateListInput,
    UpdateSegmentInput,
    UpdateSubscriberInput,
    UpsertSubscriberInput,
)

_Output = TypeVar("_Output")
_JSON = dict[str, Any]
_REFUSAL = (400, 401, 403, 404, 411, 413, 414, 415, 422)
_SETTINGS = ("AllClientLists", "OnlyThisList")
_STATES = ("active", "unconfirmed", "unsubscribed", "bounced", "deleted")
_CAMPAIGN_PATHS = {"draft": "drafts.json", "scheduled": "scheduled.json", "sent": "campaigns.json"}
_EMAIL_HEADERS = HeaderRegistry()


@dataclass(frozen=True, slots=True)
class _Write:
    method: str
    path: str
    branch: str
    payload: _JSON | None = None
    statuses: tuple[int, ...] = (200, 204)
    has_not_found: bool = False


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind an authenticated Campaign Monitor client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind an authenticated Campaign Monitor client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Return the same Call ID for each attempt of the logical write."""
        return IdempotencyKey(call_id)


class ListCampaignsOperation(_Query):
    """List draft, scheduled, or sent campaigns for one client."""

    _definition = definitions.LIST_CAMPAIGNS_DEFINITION

    async def invoke(self, call: Call, input: ListCampaignsInput) -> QueryAttempt[CampaignsPage]:
        """Run the operation through the authenticated client."""
        page = _page_numbers(input.page_number, input.page_size)
        status = input.status or "draft"
        if not _valid_id(input.client_id) or page is None or status not in _CAMPAIGN_PATHS:
            return await _read(self.client, call, None, CampaignsPage(), "listed", lambda _: CampaignsPage())
        path = f"/clients/{_path_segment(input.client_id)}/{_CAMPAIGN_PATHS[status]}"
        if status == "sent":
            path += _page_query(page)
        return await _read(
            self.client,
            call,
            path,
            CampaignsPage(),
            "listed",
            lambda value: _campaign_page(value, status, page),
        )


class GetCampaignSummaryOperation(_Query):
    """Read sent campaign result counts."""

    _definition = definitions.GET_CAMPAIGN_SUMMARY_DEFINITION

    async def invoke(self, call: Call, input: GetCampaignSummaryInput) -> QueryAttempt[CampaignSummary]:
        """Run the operation through the authenticated client."""
        path = (
            f"/campaigns/{_path_segment(input.campaign_id)}/summary.json"
            if _valid_id(input.campaign_id)
            else None
        )
        return await _read(self.client, call, path, CampaignSummary(), "found", _campaign_summary)


class CreateDraftCampaignOperation(_Mutation):
    """Create a draft campaign with hosted HTML and selected recipients."""

    _definition = definitions.CREATE_DRAFT_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: CreateDraftCampaignInput) -> MutationAttempt[CampaignIdentity]:
        """Run the operation through the authenticated client."""
        empty = CampaignIdentity()
        if (
            not _valid_id(input.client_id)
            or not input.name.strip()
            or not input.subject.strip()
            or not input.from_name.strip()
            or not _valid_email(input.from_email)
            or not _valid_email(input.reply_to)
            or not input.html_url
            or not _valid_url(input.html_url)
            or not (input.list_ids or input.segment_ids)
            or not all(_valid_id(id) for id in (*(input.list_ids or ()), *(input.segment_ids or ())))
        ):
            return _defect(call, empty)
        payload: _JSON = {
            "Name": input.name,
            "Subject": input.subject,
            "FromName": input.from_name,
            "FromEmail": input.from_email,
            "ReplyTo": input.reply_to,
            "HtmlUrl": input.html_url,
            "ListIDs": input.list_ids,
            "SegmentIDs": input.segment_ids,
        }
        if input.inline_css is not None:
            payload["InlineCss"] = input.inline_css
        return await _limited_write(
            self.client,
            call,
            self._definition,
            _Write("POST", _resource("campaigns", input.client_id), "created", payload, (201,)),
            empty,
            lambda body: CampaignIdentity(_identity(body), input.name),
            lambda: _lookup_draft(self.client, call, input.client_id, input.name),
        )


class SendCampaignOperation(_Mutation):
    """Send or schedule an existing draft campaign in the client's timezone."""

    _definition = definitions.SEND_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: SendCampaignInput) -> MutationAttempt[CampaignIdentity]:
        """Run the operation through the authenticated client."""
        empty = CampaignIdentity()
        if (
            not _valid_id(input.client_id)
            or not _valid_id(input.campaign_id)
            or not _valid_email(input.confirmation_email)
            or input.send_date
            and not _send_date(input.send_date)
        ):
            return _defect(call, empty)
        path = f"/campaigns/{_path_segment(input.campaign_id)}/send.json"
        payload = {
            "ConfirmationEmail": input.confirmation_email,
            "SendDate": input.send_date or "Immediately",
        }
        return await _limited_write(
            self.client,
            call,
            self._definition,
            _Write("POST", path, "sent", payload, (200,)),
            empty,
            lambda body: _empty_ack(body, CampaignIdentity(input.campaign_id)),
            lambda: _lookup_sent(
                self.client, call, input.client_id, input.campaign_id, bool(input.send_date)
            ),
        )


class SendCampaignPreviewOperation(_Mutation):
    """Send a draft campaign preview to selected addresses."""

    _definition = definitions.SEND_CAMPAIGN_PREVIEW_DEFINITION

    async def invoke(self, call: Call, input: SendCampaignPreviewInput) -> MutationAttempt[CampaignIdentity]:
        """Run the operation through the authenticated client."""
        empty = CampaignIdentity()
        if (
            not _valid_id(input.campaign_id)
            or not 1 <= len(input.recipients) <= 5
            or not all(map(_valid_email, input.recipients))
        ):
            return _defect(call, empty)
        path = f"/campaigns/{_path_segment(input.campaign_id)}/sendpreview.json"
        return await _limited_write(
            self.client,
            call,
            self._definition,
            _Write("POST", path, "sent", {"PreviewRecipients": input.recipients}, (200,)),
            empty,
            lambda body: _empty_ack(body, CampaignIdentity(input.campaign_id)),
        )


class UnscheduleCampaignOperation(_Mutation):
    """Move a scheduled campaign back to drafts."""

    _definition = definitions.UNSCHEDULE_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: UnscheduleCampaignInput) -> MutationAttempt[CampaignIdentity]:
        """Run the operation through the authenticated client."""
        if not _valid_id(input.campaign_id):
            return _defect(call, CampaignIdentity())
        path = f"/campaigns/{_path_segment(input.campaign_id)}/unschedule.json"
        return await _write(
            self.client,
            call,
            _Write("POST", path, "unscheduled"),
            CampaignIdentity(),
            CampaignIdentity(input.campaign_id),
        )


class DeleteCampaignOperation(_Mutation):
    """Delete a campaign by ID."""

    _definition = definitions.DELETE_CAMPAIGN_DEFINITION

    async def invoke(self, call: Call, input: DeleteCampaignInput) -> MutationAttempt[CampaignIdentity]:
        """Run the operation through the authenticated client."""
        empty = CampaignIdentity()
        if not _valid_id(input.campaign_id):
            return _defect(call, empty)
        spec = _Write("DELETE", _resource("campaigns", input.campaign_id), "deleted")
        return await _write(self.client, call, spec, empty, CampaignIdentity(id=input.campaign_id))


class ListSegmentsOperation(_Query):
    """List segment IDs and names for one subscriber list."""

    _definition = definitions.LIST_SEGMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListSegmentsInput) -> QueryAttempt[SegmentsList]:
        """Run the operation through the authenticated client."""
        path = f"/lists/{_path_segment(input.list_id)}/segments.json" if _valid_id(input.list_id) else None
        return await _read(
            self.client, call, path, SegmentsList(), "listed", lambda value: _segments(value, input.list_id)
        )


class GetSegmentOperation(_Query):
    """Read a segment's title, list, rules, and active count."""

    _definition = definitions.GET_SEGMENT_DEFINITION

    async def invoke(self, call: Call, input: GetSegmentInput) -> QueryAttempt[SegmentProfile]:
        """Run the operation through the authenticated client."""
        path = _resource("segments", input.segment_id) if _valid_id(input.segment_id) else None
        return await _read(
            self.client,
            call,
            path,
            SegmentProfile(),
            "found",
            lambda value: _segment_profile(value, input.segment_id),
        )


class CreateSegmentOperation(_Mutation):
    """Create a segment with optional rule groups."""

    _definition = definitions.CREATE_SEGMENT_DEFINITION

    async def invoke(self, call: Call, input: CreateSegmentInput) -> MutationAttempt[SegmentIdentity]:
        """Run the operation through the authenticated client."""
        empty = SegmentIdentity()
        if not _valid_id(input.list_id) or not input.title.strip() or not _valid_groups(input.rule_groups):
            return _defect(call, empty)
        spec = _Write(
            "POST",
            _resource("segments", input.list_id),
            "created",
            _segment_payload(input.title, input.rule_groups),
            (201,),
        )
        return await _limited_write(
            self.client,
            call,
            self._definition,
            spec,
            empty,
            lambda body: SegmentIdentity(_identity(body), input.list_id, input.title),
        )


class UpdateSegmentOperation(_Mutation):
    """Replace a segment's title and optionally its complete rule groups."""

    _definition = definitions.UPDATE_SEGMENT_DEFINITION

    async def invoke(self, call: Call, input: UpdateSegmentInput) -> MutationAttempt[SegmentIdentity]:
        """Run the operation through the authenticated client."""
        empty = SegmentIdentity()
        if not _valid_id(input.segment_id) or not input.title.strip() or not _valid_groups(input.rule_groups):
            return _defect(call, empty)
        spec = _Write(
            "PUT",
            _resource("segments", input.segment_id),
            "updated",
            _segment_payload(input.title, input.rule_groups),
            has_not_found=True,
        )
        return await _write(
            self.client, call, spec, empty, SegmentIdentity(id=input.segment_id, title=input.title)
        )


class DeleteSegmentOperation(_Mutation):
    """Delete one segment by ID."""

    _definition = definitions.DELETE_SEGMENT_DEFINITION

    async def invoke(self, call: Call, input: DeleteSegmentInput) -> MutationAttempt[SegmentIdentity]:
        """Run the operation through the authenticated client."""
        empty = SegmentIdentity()
        if not _valid_id(input.segment_id):
            return _defect(call, empty)
        spec = _Write("DELETE", _resource("segments", input.segment_id), "deleted")
        return await _write(self.client, call, spec, empty, SegmentIdentity(id=input.segment_id))


class GetListOperation(_Query):
    """Read one subscriber list's settings."""

    _definition = definitions.GET_LIST_DEFINITION

    async def invoke(self, call: Call, input: GetListInput) -> QueryAttempt[ListProfile]:
        """Run the operation through the authenticated client."""
        path = _resource("lists", input.list_id) if _valid_id(input.list_id) else None
        return await _read(
            self.client, call, path, ListProfile(), "found", lambda value: _list_profile(value, input.list_id)
        )


class CreateListOperation(_Mutation):
    """Create a subscriber list for one client."""

    _definition = definitions.CREATE_LIST_DEFINITION

    async def invoke(self, call: Call, input: CreateListInput) -> MutationAttempt[ListIdentity]:
        """Run the operation through the authenticated client."""
        empty = ListIdentity()
        payload = _list_settings(input)
        if not _valid_id(input.client_id) or payload is None:
            return _defect(call, empty)
        return await _limited_write(
            self.client,
            call,
            self._definition,
            _Write("POST", _resource("lists", input.client_id), "created", payload, (201,)),
            empty,
            lambda body: ListIdentity(_identity(body), input.title),
        )


class UpdateListOperation(_Mutation):
    """Replace one list's basic settings without suppression-list scrubbing."""

    _definition = definitions.UPDATE_LIST_DEFINITION

    async def invoke(self, call: Call, input: UpdateListInput) -> MutationAttempt[ListIdentity]:
        """Run the operation through the authenticated client."""
        empty = ListIdentity()
        payload = _list_settings(input)
        if not _valid_id(input.list_id) or payload is None:
            return _defect(call, empty)
        payload.update(AddUnsubscribesToSuppList=False, ScrubActiveWithSuppList=False)
        spec = _Write("PUT", _resource("lists", input.list_id), "updated", payload, has_not_found=True)
        return await _write(self.client, call, spec, empty, ListIdentity(input.list_id, input.title))


class DeleteListOperation(_Mutation):
    """Delete one subscriber list by ID."""

    _definition = definitions.DELETE_LIST_DEFINITION

    async def invoke(self, call: Call, input: DeleteListInput) -> MutationAttempt[ListIdentity]:
        """Run the operation through the authenticated client."""
        empty = ListIdentity()
        if not _valid_id(input.list_id):
            return _defect(call, empty)
        spec = _Write("DELETE", _resource("lists", input.list_id), "deleted")
        return await _write(self.client, call, spec, empty, ListIdentity(id=input.list_id))


class ListSubscribersOperation(_Query):
    """List one page of subscribers in a selected list state."""

    _definition = definitions.LIST_SUBSCRIBERS_DEFINITION

    async def invoke(self, call: Call, input: ListSubscribersInput) -> QueryAttempt[SubscribersPage]:
        """Run the operation through the authenticated client."""
        page = _page_numbers(input.page_number, input.page_size)
        state = input.state or "active"
        if not _valid_id(input.list_id) or page is None or state not in _STATES:
            return await _read(
                self.client, call, None, SubscribersPage(), "listed", lambda _: SubscribersPage()
            )
        path = f"/lists/{_path_segment(input.list_id)}/{state}.json" + _page_query(page)
        return await _read(
            self.client, call, path, SubscribersPage(), "listed", lambda value: _subscribers(value, page)
        )


class ListSubscriberListsOperation(_Query):
    """List subscriber list IDs and names for one client."""

    _definition = definitions.LIST_SUBSCRIBER_LISTS_DEFINITION

    async def invoke(self, call: Call, input: ListSubscriberListsInput) -> QueryAttempt[SubscriberLists]:
        """Run the operation through the authenticated client."""
        path = f"/clients/{_path_segment(input.client_id)}/lists.json" if _valid_id(input.client_id) else None
        return await _read(self.client, call, path, SubscriberLists(), "listed", _subscriber_lists)


class GetSubscriberOperation(_Query):
    """Read one subscriber's email, name, and state."""

    _definition = definitions.GET_SUBSCRIBER_DEFINITION

    async def invoke(self, call: Call, input: GetSubscriberInput) -> QueryAttempt[SubscriberProfile]:
        """Run the operation through the authenticated client."""
        path = (
            _subscriber_path(input.list_id, input.email)
            if _valid_id(input.list_id) and _valid_email(input.email)
            else None
        )
        return await _read(self.client, call, path, SubscriberProfile(), "found", _subscriber_profile)


class UpsertSubscriberOperation(_Mutation):
    """Add a subscriber or replace the existing subscriber's name."""

    _definition = definitions.UPSERT_SUBSCRIBER_DEFINITION

    async def invoke(self, call: Call, input: UpsertSubscriberInput) -> MutationAttempt[SubscriberIdentity]:
        """Run the operation through the authenticated client."""
        return await _change_subscriber(self.client, call, input.list_id, input.email, input.name, False)


class UpdateSubscriberOperation(_Mutation):
    """Replace one existing subscriber's name without resubscribing."""

    _definition = definitions.UPDATE_SUBSCRIBER_DEFINITION

    async def invoke(self, call: Call, input: UpdateSubscriberInput) -> MutationAttempt[SubscriberIdentity]:
        """Run the operation through the authenticated client."""
        return await _change_subscriber(self.client, call, input.list_id, input.email, input.name, True)


class DeleteSubscriberOperation(_Mutation):
    """Mark one active subscriber deleted in a list."""

    _definition = definitions.DELETE_SUBSCRIBER_DEFINITION

    async def invoke(self, call: Call, input: DeleteSubscriberInput) -> MutationAttempt[SubscriberIdentity]:
        """Run the operation through the authenticated client."""
        empty = SubscriberIdentity()
        if not _valid_id(input.list_id) or not _valid_email(input.email):
            return _defect(call, empty)
        spec = _Write("DELETE", _subscriber_path(input.list_id, input.email), "deleted")
        return await _write(self.client, call, spec, empty, SubscriberIdentity(input.email))


class UnsubscribeSubscriberOperation(_Mutation):
    """Unsubscribe one active subscriber and apply the list's suppression policy."""

    _definition = definitions.UNSUBSCRIBE_SUBSCRIBER_DEFINITION

    async def invoke(
        self, call: Call, input: UnsubscribeSubscriberInput
    ) -> MutationAttempt[SubscriberIdentity]:
        """Run the operation through the authenticated client."""
        empty = SubscriberIdentity()
        if not _valid_id(input.list_id) or not _valid_email(input.email):
            return _defect(call, empty)
        path = f"/subscribers/{_path_segment(input.list_id)}/unsubscribe.json"
        return await _write(
            self.client,
            call,
            _Write("POST", path, "unsubscribed", {"EmailAddress": input.email}, (200,)),
            empty,
            SubscriberIdentity(input.email),
            confirm=lambda: _confirm_unsubscribe(
                self.client, call, _subscriber_path(input.list_id, input.email), input.email
            ),
        )


def _failure(call: Call, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "campaignmonitor", call.operation.operation_id, message)


def _defect(call: Call, empty: _Output) -> MutationAttempt[_Output]:
    return _terminal(call, empty, "defect", FailureKind.VALIDATION, "Campaign Monitor input is invalid")


def _terminal(
    call: Call,
    empty: _Output,
    branch: str,
    kind: FailureKind,
    message: str,
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(call, kind, message))


def _retry(call: Call, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(call, kind, "Campaign Monitor request may be retried"), delay)


def _retry_kind(status: int) -> FailureKind:
    return FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY


def _response_failure(result: _Exchange) -> FailureKind | None:
    if result.error == "too_large":
        return FailureKind.RESPONSE_TOO_LARGE
    return FailureKind.TRANSPORT if result.error else None


async def _read(
    client: Client,
    call: Call,
    path: str | None,
    empty: _Output,
    branch: str,
    parse: Callable[[object], _Output],
) -> QueryAttempt[_Output]:
    def terminal(id: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(id, empty, Receipt(), _failure(call, kind, message))

    if path is None:
        return terminal("defect", FailureKind.VALIDATION, "Campaign Monitor input is invalid")
    result = await client._request(call, "GET", path)
    if result.error == "credential":
        return terminal("defect", FailureKind.AUTHENTICATION, "Campaign Monitor credentials are invalid")
    if result.error == "request":
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT, "Campaign Monitor request failed"))
    if result.status in (408, 429) or result.status >= 500:
        return QueryAttempt.retry(
            _failure(call, _retry_kind(result.status), "Campaign Monitor asked to retry"), result.retry_after
        )
    if result.status == 404 and branch == "found":
        return terminal("notFound", FailureKind.NOT_FOUND, "Campaign Monitor did not find the resource")
    if result.status != 200:
        return terminal(
            "providerRejected", FailureKind.PROVIDER_REJECTION, "Campaign Monitor rejected the read"
        )
    if result.error == "too_large":
        return terminal(
            "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Campaign Monitor response exceeded the limit"
        )
    if result.error:
        return QueryAttempt.retry(
            _failure(call, FailureKind.TRANSPORT, "Campaign Monitor response was interrupted")
        )
    try:
        return QueryAttempt.branch_result(branch, parse(json.loads(result.body)), Receipt())
    except ValueError:
        return terminal("invalidResponse", FailureKind.PROTOCOL, "Campaign Monitor returned invalid JSON")


async def _write(
    client: Client,
    call: Call,
    spec: _Write,
    empty: _Output,
    value: _Output,
    parse: Callable[[bytes], bool] | None = None,
    confirm: Callable[[], Awaitable[MutationAttempt[_Output]]] | None = None,
) -> MutationAttempt[_Output]:
    result = await client._request(call, spec.method, spec.path, spec.payload)
    repeated = call.context is not None and call.context.attempt > 1
    if result.error == "credential":
        if repeated:
            return _retry(call, FailureKind.TRANSPORT)
        return _terminal(
            call, empty, "defect", FailureKind.AUTHENTICATION, "Campaign Monitor credentials are invalid"
        )
    if result.error == "request":
        return _retry(call, FailureKind.TRANSPORT)
    if result.status in (408, 429) or result.status >= 500:
        return _retry(call, _retry_kind(result.status), result.retry_after)
    if confirm is not None and result.status == 400 and _not_in_list(result):
        return await confirm()
    if result.status not in spec.statuses:
        if repeated or not _definite_refusal(result):
            return _retry(call, FailureKind.TRANSPORT)
        if result.status == 404 and spec.has_not_found:
            return _terminal(
                call, empty, "notFound", FailureKind.NOT_FOUND, "Campaign Monitor did not find the resource"
            )
        return _terminal(
            call,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            "Campaign Monitor rejected the write",
        )
    error = _response_failure(result)
    if error is not None:
        return _retry(call, error)
    if not (parse(result.body) if parse is not None else len(result.body) == 0):
        return _retry(call, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result(spec.branch, value, Receipt())


async def _limited_write(
    client: Client,
    call: Call,
    contract: MutationDefinition,
    spec: _Write,
    empty: _Output,
    parse: Callable[[bytes], _Output],
    read_back: Callable[[], Awaitable[_Output | None]] | None = None,
) -> MutationAttempt[_Output]:
    def uncertain(kind: FailureKind) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(
            empty, _failure(call, kind, "Campaign Monitor write could not be confirmed"), Receipt()
        )

    try:
        fence = Fence(call, contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _terminal(
            call, empty, "defect", FailureKind.LOCAL_DEFECT, "Campaign Monitor dispatch fence is invalid"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(call, FailureKind.TRANSPORT)
    if read_back is not None and decision.kind != DecisionKind.SEND_ALLOWED:
        confirmed = await read_back()
        if confirmed is not None:
            return MutationAttempt.branch_result(spec.branch, confirmed, Receipt())
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return uncertain(FailureKind.TRANSPORT)
    at_cap = decision.prior_send_upper_bound + 1 >= call.max_sends

    async def dispatch(_: datetime) -> _Exchange:
        return await client._request(call, spec.method, spec.path, spec.payload)

    try:
        result = await fence.dispatch(dispatch)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _retry(call, FailureKind.AVAILABILITY)
    except TimeoutError:
        return uncertain(FailureKind.TRANSPORT) if at_cap else _retry(call, FailureKind.TRANSPORT)
    if result.status in (429, 503):
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return _retry(call, FailureKind.AVAILABILITY)
        return _retry(call, _retry_kind(result.status), result.retry_after)
    if result.error or result.status == 408 or result.status >= 500:
        return uncertain(FailureKind.TRANSPORT) if at_cap else _retry(call, FailureKind.TRANSPORT)
    if result.status not in spec.statuses:
        if decision.prior_send_upper_bound or not _definite_refusal(result):
            return _retry(call, FailureKind.TRANSPORT)
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return _retry(call, FailureKind.TRANSPORT)
        return _terminal(
            call,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            "Campaign Monitor rejected the write",
        )
    try:
        return MutationAttempt.branch_result(spec.branch, parse(result.body), Receipt())
    except ValueError:
        return uncertain(FailureKind.PROTOCOL) if at_cap else _retry(call, FailureKind.PROTOCOL)


def _definite_refusal(result: _Exchange) -> bool:
    if result.error or result.status not in _REFUSAL:
        return False
    try:
        body = _object(json.loads(result.body))
    except ValueError:
        return False
    return (
        body.get("success") is not True
        and all(body.get(k) in (None, {}, []) for k in ("data", "result", "results"))
        and any(
            body.get(k) not in (None, "", [], {})
            for k in ("code", "message", "error", "errors", "errorInfo", "Code", "Message")
        )
    )


def _object(value: object) -> _JSON:
    if not isinstance(value, dict):
        raise ValueError("Campaign Monitor object is missing")
    return value


def _array(value: object) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("Campaign Monitor list is missing")
    return value


def _field(value: _JSON, name: str) -> Any:
    if name in value:
        return value[name]
    return next((item for key, item in value.items() if key.casefold() == name.casefold()), None)


def _text(value: _JSON, name: str, *, required: bool = False) -> str:
    text = _field(value, name)
    if text is None and not required:
        return ""
    if not isinstance(text, str) or (required and not text):
        raise ValueError("Campaign Monitor text field is invalid")
    return text


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("Campaign Monitor integer is invalid")
    return value


def _count(row: _JSON, name: str) -> int:
    amount = _integer(_field(row, name))
    if amount < 0:
        raise ValueError("Campaign Monitor returned a negative count")
    return amount


def _page_numbers(number: int, size: int) -> tuple[int, int] | None:
    try:
        number, size = _integer(number), _integer(size)
        if number >= 0 and 0 <= size <= 1000:
            return number or 1, size or 100
    except ValueError:
        return None
    return None


def _counts(row: _JSON, page: tuple[int, int]) -> tuple[int, int, int, int]:
    number = _count(row, "PageNumber")
    size = _count(row, "PageSize")
    if (number, size) != page:
        raise ValueError("Campaign Monitor page does not match the request")
    return number, size, _count(row, "TotalNumberOfRecords"), _count(row, "NumberOfPages")


def _path_segment(value: str) -> str:
    return quote(value, safe="$&+:=@")


def _resource(kind: str, id: str) -> str:
    return f"/{kind}/{_path_segment(id)}.json"


def _subscriber_path(id: str, email: str = "") -> str:
    path = _resource("subscribers", id)
    return path + "?" + urlencode({"email": email}) if email else path


def _page_query(page: tuple[int, int]) -> str:
    return "?" + urlencode({"page": page[0], "pagesize": page[1]})


def _valid_id(value: object) -> bool:
    return (
        isinstance(value, str)
        and bool(value)
        and value.strip() == value
        and not any(c in value for c in "/?#\r\n")
    )


def _identity(body: bytes) -> str:
    value = json.loads(body)
    if not isinstance(value, str) or not _valid_id(value):
        raise ValueError("Campaign Monitor returned an invalid ID")
    return value


def _valid_email(value: str) -> bool:
    if not value or "@" not in value or any(char in value for char in '"\r\n'):
        return False
    try:
        header = _EMAIL_HEADERS("to", value)
    except (ValueError, HeaderParseError):
        return False
    return (
        isinstance(header, AddressHeader)
        and len(header.addresses) == 1
        and header.addresses[0].addr_spec == value
        and all(isinstance(defect, NonASCIILocalPartDefect) for defect in header.defects)
    )


def _valid_url(value: str) -> bool:
    if not value:
        return True
    try:
        parsed = urlsplit(value)
        return (
            value.startswith("https:")
            and bool(parsed.netloc)
            and parsed.username is None
            and not parsed.fragment
        )
    except ValueError:
        return False


def _send_date(value: str) -> bool:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{1,2}:[0-9]{2}", value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d %H:%M")
    except ValueError:
        return False
    return True


def _empty_ack(body: bytes, value: _Output) -> _Output:
    if body:
        raise ValueError("Campaign Monitor returned an unexpected confirmation body")
    return value


def _returned_email(body: bytes, expected: str) -> bool:
    try:
        value = json.loads(body)
        return isinstance(value, str) and value.casefold() == expected.casefold()
    except ValueError:
        return False


def _not_in_list(result: _Exchange) -> bool:
    try:
        return _integer(_field(_object(json.loads(result.body)), "Code")) == 203
    except ValueError:
        return False


def _campaign_page(value: object, status: str, page: tuple[int, int]) -> CampaignsPage:
    if status == "sent":
        row = _object(value)
        rows = _array(_field(row, "Results"))
        counts = _counts(row, page)
    else:
        rows = _array(value)
        counts = (1, len(rows), len(rows), 1)
    campaigns = []
    for row in map(_object, rows):
        id = _text(row, "CampaignID")
        if not _valid_id(id):
            raise ValueError("Campaign Monitor campaign ID is invalid")
        campaigns.append(
            CampaignProfile(id, _text(row, "Name", required=True), _text(row, "Subject"), status)
        )
    return CampaignsPage(tuple(campaigns), *counts)


def _campaign_summary(value: object) -> CampaignSummary:
    row = _object(value)
    return CampaignSummary(
        _text(row, "Name", required=True),
        _count(row, "Recipients"),
        _count(row, "TotalOpened"),
        _count(row, "Clicks"),
        _count(row, "Unsubscribed"),
    )


def _segment(value: object) -> SegmentIdentity:
    row = _object(value)
    id, list_id = _text(row, "SegmentID"), _text(row, "ListID")
    if not _valid_id(id) or not _valid_id(list_id):
        raise ValueError("Campaign Monitor segment IDs are invalid")
    return SegmentIdentity(id, list_id, _text(row, "Title", required=True))


def _segments(value: object, list_id: str) -> SegmentsList:
    segments = tuple(_segment(row) for row in _array(value))
    if any(segment.list_id != list_id for segment in segments):
        raise ValueError("Campaign Monitor segment belongs to a different list")
    return SegmentsList(segments)


def _segment_profile(value: object, id: str) -> SegmentProfile:
    identity = _segment(value)
    row = _object(value)
    if identity.id != id:
        raise ValueError("Campaign Monitor returned a different segment")
    groups = []
    for group in _array(_field(row, "RuleGroups")):
        rules = tuple(
            SegmentRule(_text(rule, "RuleType", required=True), _text(rule, "Clause", required=True))
            for rule in map(_object, _array(_field(_object(group), "Rules")))
        )
        groups.append(SegmentRuleGroup(rules))
    return SegmentProfile(
        identity.id, identity.list_id, identity.title, _count(row, "ActiveSubscribers"), tuple(groups)
    )


def _valid_groups(groups: tuple[SegmentRuleGroup, ...] | None) -> bool:
    return all(
        group.rules and all(rule.rule_type.strip() and rule.clause.strip() for rule in group.rules)
        for group in (groups or ())
    )


def _segment_payload(title: str, groups: tuple[SegmentRuleGroup, ...] | None) -> _JSON:
    result: _JSON = {"Title": title}
    if groups is not None:
        result["RuleGroups"] = [
            {"Rules": [{"RuleType": rule.rule_type, "Clause": rule.clause} for rule in group.rules]}
            for group in groups
        ]
    return result


def _list_profile(value: object, id: str) -> ListProfile:
    row = _object(value)
    setting = _text(row, "UnsubscribeSetting")
    confirmed = _field(row, "ConfirmedOptIn")
    if (
        _text(row, "ListID") != id
        or setting not in _SETTINGS
        or (confirmed is not None and type(confirmed) is not bool)
    ):
        raise ValueError("Campaign Monitor list settings are invalid")
    return ListProfile(
        id,
        _text(row, "Title", required=True),
        setting,
        bool(confirmed),
        _text(row, "UnsubscribePage"),
        _text(row, "ConfirmationSuccessPage"),
    )


def _list_settings(input: CreateListInput | UpdateListInput) -> _JSON | None:
    if (
        not input.title
        or input.title.strip() != input.title
        or input.unsubscribe_setting not in _SETTINGS
        or not _valid_url(input.unsubscribe_page)
        or not _valid_url(input.confirmation_success_page)
    ):
        return None
    result: _JSON = {
        "Title": input.title,
        "UnsubscribeSetting": input.unsubscribe_setting,
        "ConfirmedOptIn": input.confirmed_opt_in,
    }
    if input.unsubscribe_page:
        result["UnsubscribePage"] = input.unsubscribe_page
    if input.confirmation_success_page:
        result["ConfirmationSuccessPage"] = input.confirmation_success_page
    return result


def _subscriber_profile(value: object) -> SubscriberProfile:
    row = _object(value)
    return SubscriberProfile(
        _text(row, "EmailAddress", required=True), _text(row, "Name"), _text(row, "State", required=True)
    )


def _subscribers(value: object, page: tuple[int, int]) -> SubscribersPage:
    row = _object(value)
    subscribers = tuple(_subscriber_profile(item) for item in _array(_field(row, "Results")))
    if any(not _valid_email(subscriber.email) for subscriber in subscribers):
        raise ValueError("Campaign Monitor subscriber email is invalid")
    return SubscribersPage(subscribers, *_counts(row, page))


def _subscriber_lists(value: object) -> SubscriberLists:
    return SubscriberLists(
        tuple(
            SubscriberListIdentity(_text(row, "ListID", required=True), _text(row, "Name", required=True))
            for row in map(_object, _array(value))
        )
    )


async def _lookup_draft(client: Client, call: Call, client_id: str, name: str) -> CampaignIdentity | None:
    result = await client._request(call, "GET", f"/clients/{_path_segment(client_id)}/drafts.json")
    if result.error or result.status != 200:
        return None
    try:
        rows = [
            (_text(row, "Name"), _text(row, "CampaignID"))
            for row in map(_object, _array(json.loads(result.body)))
        ]
        matches = [id for title, id in rows if title == name]
        if len(matches) == 1 and _valid_id(matches[0]):
            return CampaignIdentity(matches[0], name)
    except ValueError:
        return None
    return None


async def _lookup_sent(
    client: Client,
    call: Call,
    client_id: str,
    id: str,
    scheduled: bool,
) -> CampaignIdentity | None:
    endpoint = "scheduled.json" if scheduled else "campaigns.json?page=1&pagesize=1000"
    result = await client._request(call, "GET", f"/clients/{_path_segment(client_id)}/{endpoint}")
    if result.error or result.status != 200:
        return None
    try:
        value = json.loads(result.body)
        rows = _array(value if scheduled else _field(_object(value), "Results"))
        ids = [_text(_object(row), "CampaignID") for row in rows]
        return CampaignIdentity(id) if id in ids else None
    except ValueError:
        return None


def _subscriber_payload(email: str, name: str) -> _JSON:
    return {
        "EmailAddress": email,
        "Name": name,
        "Resubscribe": False,
        "RestartSubscriptionBasedAutoresponders": False,
    }


async def _confirm_unsubscribe(
    client: Client,
    call: Call,
    path: str,
    email: str,
) -> MutationAttempt[SubscriberIdentity]:
    result = await client._request(call, "GET", path)
    if result.error in ("credential", "request"):
        return _retry(call, FailureKind.TRANSPORT)
    if result.status in (408, 429) or result.status >= 500:
        return _retry(call, _retry_kind(result.status), result.retry_after)
    if result.status != 200:
        return _retry(call, FailureKind.TRANSPORT)
    error = _response_failure(result)
    if error is not None:
        return _retry(call, error)
    try:
        subscriber = _subscriber_profile(json.loads(result.body))
        if subscriber.email.casefold() != email.casefold():
            return _retry(call, FailureKind.PROTOCOL)
    except ValueError:
        return _retry(call, FailureKind.PROTOCOL)
    if subscriber.state != "Unsubscribed":
        return _retry(call, FailureKind.TRANSPORT)
    return MutationAttempt.branch_result("unsubscribed", SubscriberIdentity(email), Receipt())


async def _change_subscriber(
    client: Client,
    call: Call,
    id: str,
    email: str,
    name: str,
    update: bool,
) -> MutationAttempt[SubscriberIdentity]:
    empty = SubscriberIdentity()
    if not _valid_id(id) or not _valid_email(email) or not name.strip():
        return _defect(call, empty)
    spec = _Write(
        "PUT" if update else "POST",
        _subscriber_path(id, email if update else ""),
        "updated" if update else "saved",
        _subscriber_payload(email, name),
        (200 if update else 201,),
        has_not_found=update,
    )
    return await _write(
        client, call, spec, empty, SubscriberIdentity(email), lambda body: _returned_email(body, email)
    )
