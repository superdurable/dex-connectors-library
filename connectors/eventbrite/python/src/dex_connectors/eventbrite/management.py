# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Eventbrite event, attendee, order, and ticket class operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Generic, TypeVar, cast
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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions as contracts
from ._generated import models
from .client import Client, _Exchange, _is_numeric_id, _Outcome, _page_number, _pagination

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Created = TypeVar("_Created", models.EventMetadata, models.TicketClassMetadata)
_Row = TypeVar("_Row")
_Document = dict[str, object]
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_AUTH = "Eventbrite Private Token is unavailable or invalid"
_UTC_TIMESTAMP = re.compile(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:[.,](\d+))?Z", re.ASCII)
_ESCAPE_HTML = str.maketrans({"&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&#34;"})


class _Operation(Generic[_Input, _Output]):
    operation: str
    output: type[_Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Eventbrite client is required")
        self.client = client

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "eventbrite", self.operation, message)


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self.contract

    def _defect(self) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(
            "defect",
            self.output(),
            Receipt(),
            self._failure(FailureKind.VALIDATION, "Eventbrite input is invalid"),
        )

    async def _read(
        self, call: Call, path: str, decode: Callable[[object], _Output], branch: str
    ) -> QueryAttempt[_Output]:
        response = await self.client.get(call, self.operation, path, True)
        if isinstance(response, _Outcome):
            return response.with_empty(self.output())
        try:
            result = decode(response)
        except (ValueError, RecursionError):
            return QueryAttempt.branch_result(
                "invalidResponse",
                self.output(),
                Receipt(),
                self._failure(FailureKind.PROTOCOL, "Eventbrite returned invalid metadata"),
            )
        return QueryAttempt.branch_result(branch, result, Receipt())


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Use the stable call identity for repeated attempts."""
        return IdempotencyKey(call_id)

    def _branch(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self.output(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _defect(self) -> MutationAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, "Eventbrite input is invalid")

    def _success(self, call: Call, branch: str, value: _Output, identity: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, value, _receipt(call, identity))

    def _transient(self, exchange: _Exchange) -> MutationAttempt[_Output] | None:
        if exchange.error == "credential":
            return self._branch("defect", FailureKind.AUTHENTICATION, _AUTH)
        if exchange.status == 429:
            return self._retry(FailureKind.RATE_LIMIT, "Eventbrite rate limited the request", exchange.delay)
        if exchange.error == "request" or exchange.status == 408 or exchange.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Eventbrite outcome is not confirmed", exchange.delay
            )
        return None

    def _classify(
        self, exchange: _Exchange, *, publish_read: bool = False
    ) -> MutationAttempt[_Output] | None:
        temporary = self._transient(exchange)
        if temporary is not None:
            return temporary
        if exchange.status != 200:
            if not publish_read and not _definite_refusal(exchange):
                return self._retry(
                    FailureKind.AVAILABILITY, "Eventbrite response does not prove refusal", exchange.delay
                )
            if exchange.status == 404:
                return self._branch("notFound", FailureKind.NOT_FOUND, "Eventbrite resource was not found")
            return self._branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Eventbrite rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            if publish_read:
                return self._branch(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Eventbrite event response exceeded the limit",
                )
            return self._retry(FailureKind.RESPONSE_TOO_LARGE, "Eventbrite response exceeded the limit")
        if exchange.error:
            return self._retry(FailureKind.TRANSPORT, "Eventbrite response was interrupted")
        return None


class _EventChange(_Mutation[_Input, models.EventMetadata]):
    output = models.EventMetadata

    async def _read_event(
        self, call: Call, path: str, *, publish_read: bool = False
    ) -> models.EventMetadata | MutationAttempt[models.EventMetadata]:
        exchange = await self.client._request(call, "GET", path)
        decision = self._classify(exchange, publish_read=publish_read)
        if decision is not None:
            return decision
        try:
            return _event(_decode(exchange.body))
        except ValueError:
            return self._branch(
                "invalidResponse", FailureKind.PROTOCOL, "Eventbrite returned invalid event metadata"
            )

    async def _change_state(
        self, call: Call, event_id: str, action: str, branch: str, status: str
    ) -> MutationAttempt[models.EventMetadata]:
        if not _is_numeric_id(event_id):
            return self._defect()
        path = _event_path(event_id)
        is_publish = action == "publish"
        current = await self._read_event(call, path, publish_read=is_publish)
        if not isinstance(current, models.EventMetadata):
            return current
        if current.status == status:
            return self._success(call, branch, current, current.id)
        exchange = await self.client._request(call, "POST", path + action + "/")
        decision = self._classify(exchange)
        if decision is not None:
            return decision
        if not _confirmed(exchange.body, branch, is_flag_map=not is_publish):
            return self._retry(FailureKind.PROTOCOL, "Eventbrite did not confirm the requested action")
        current = await self._read_event(call, path, publish_read=is_publish)
        if not isinstance(current, models.EventMetadata):
            if is_publish and current.kind == "retry":
                return current
            return self._retry(FailureKind.AVAILABILITY, "Changed event is not yet readable")
        if current.status != status:
            return self._retry(FailureKind.AVAILABILITY, "Requested event state is not yet visible")
        return self._success(call, branch, current, current.id)


class _LimitedCreate(_Mutation[_Input, _Created]):
    branch: str

    async def _create(
        self,
        call: Call,
        path: str,
        payload: object,
        decode: Callable[[object], _Created],
        read_path: Callable[[str], str],
        *,
        read_decode: Callable[[object], _Created] | None = None,
    ) -> MutationAttempt[_Created]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self._branch(
                "defect", FailureKind.LOCAL_DEFECT, "Eventbrite dispatch fence is unavailable"
            )
        decision = await fence.decide()
        checkpoint = self._failure(FailureKind.AVAILABILITY, "Eventbrite dispatch checkpoint is unavailable")
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(checkpoint)
        provider_id = decision.marker.provider_id if decision.marker else ""
        if decision.kind == DecisionKind.READ_BACK_REQUIRED or provider_id:
            return await self._read_back(call, provider_id, read_path, read_decode or decode)
        prior = decision.prior_send_upper_bound
        token = await self.client._resolve_token(call)
        if not token and not prior:
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return MutationAttempt.retry(checkpoint)
            return self._branch("defect", FailureKind.AUTHENTICATION, _AUTH)

        async def send(_: datetime) -> _Exchange:
            if not token:
                return _Exchange(error="credential")
            return await self.client._send(token, "POST", path, payload)

        try:
            exchange = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return MutationAttempt.retry(checkpoint)
        except TimeoutError:
            return self._uncertain(call, FailureKind.TRANSPORT)
        can_resend = prior + 1 < call.max_sends
        if exchange.error == "credential":
            return self._uncertain(call, FailureKind.AUTHENTICATION)
        if exchange.status in (429, 503):
            if not await _record_refusal(fence):
                return MutationAttempt.retry(checkpoint)
            kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Eventbrite did not accept the request", exchange.delay)
        if not 200 <= exchange.status < 300:
            if not _definite_refusal(exchange):
                return self._unknown(call, can_resend, FailureKind.AVAILABILITY, exchange.delay)
            is_missing_copy = self.operation == "copyEvent" and exchange.status == 404
            kind = FailureKind.NOT_FOUND if is_missing_copy else FailureKind.PROVIDER_REJECTION
            if prior:
                return self._unknown(call, can_resend, kind, exchange.delay)
            if not await _record_refusal(fence):
                return MutationAttempt.retry(checkpoint)
            return self._branch(
                "notFound" if is_missing_copy else "providerRejected",
                kind,
                f"Eventbrite refused creation with HTTP {exchange.status}",
            )
        if exchange.error:
            return self._unknown(call, can_resend, FailureKind.PROTOCOL)
        try:
            created = decode(_decode(exchange.body))
        except ValueError:
            return self._unknown(call, can_resend, FailureKind.PROTOCOL)
        try:
            await fence.record_provider_id(created.id)
        except (CheckpointError, DispatchNotAllowedError):
            # The response already identifies the created resource.
            pass
        return self._success(call, self.branch, created, created.id)

    async def _read_back(
        self,
        call: Call,
        provider_id: str,
        path: Callable[[str], str],
        decode: Callable[[object], _Created],
    ) -> MutationAttempt[_Created]:
        if not _is_numeric_id(provider_id):
            return self._uncertain(call, FailureKind.PROTOCOL)
        exchange = await self.client._request(call, "GET", path(provider_id))
        if exchange.error or exchange.status in (404, 429) or exchange.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Created Eventbrite resource is not yet readable", exchange.delay
            )
        if exchange.status != 200:
            return self._uncertain(call, FailureKind.PROVIDER_REJECTION, provider_id)
        try:
            created = decode(_decode(exchange.body))
            if created.id != provider_id:
                raise ValueError("Eventbrite returned a different resource")
        except ValueError:
            return self._uncertain(call, FailureKind.PROTOCOL, provider_id)
        return self._success(call, self.branch, created, created.id)

    def _unknown(
        self, call: Call, can_resend: bool, kind: FailureKind, delay: float = 0
    ) -> MutationAttempt[_Created]:
        if can_resend:
            return self._retry(kind, "Eventbrite creation outcome is unknown", delay)
        return self._uncertain(call, kind)

    def _uncertain(self, call: Call, kind: FailureKind, provider_id: str = "") -> MutationAttempt[_Created]:
        return MutationAttempt.uncertain(
            self.output(),
            self._failure(kind, "Eventbrite creation may have succeeded"),
            _receipt(call, provider_id),
        )


async def _record_refusal(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _receipt(call: Call, identity: str) -> Receipt:
    return Receipt(call.id, "eventbrite", datetime.now(UTC), call.idempotency_key, identity)


def _decode(body: bytes) -> object:
    try:
        return cast(object, json.loads(body))
    except RecursionError as error:
        raise ValueError("Eventbrite response is nested too deeply") from error


def _document(value: object) -> _Document:
    if not isinstance(value, dict):
        raise ValueError("Eventbrite JSON object is required")
    return cast(_Document, value)


def _definite_refusal(exchange: _Exchange) -> bool:
    if exchange.error or exchange.status not in _REFUSAL_STATUSES:
        return False
    try:
        body = _document(_decode(exchange.body))
    except ValueError:
        return False
    return (
        isinstance(body.get("error"), str)
        and bool(body["error"])
        and isinstance(body.get("error_description"), str)
        and bool(body["error_description"])
        and type(body.get("status_code")) is int
        and body["status_code"] == exchange.status
        and body.get("id") is None
        and body.get("event") is None
    )


def _confirmed(body: bytes, field: str, *, is_flag_map: bool = False) -> bool:
    try:
        answer = _document(_decode(body))
    except ValueError:
        return False
    return answer.get(field) is True and (
        not is_flag_map or all(value is None or isinstance(value, bool) for value in answer.values())
    )


def _text(row: _Document, field: str, *, required: bool = False) -> str:
    value = row.get(field)
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value):
        raise ValueError("Eventbrite text field is invalid")
    return value


def _identity(row: _Document, field: str) -> str:
    value = _text(row, field, required=True)
    if not _is_numeric_id(value):
        raise ValueError("Eventbrite identity is invalid")
    return value


def _event(value: object) -> models.EventMetadata:
    row = _document(value)
    name = row.get("name")
    if name is None:
        name = {}
    name = _text(_document(name), "text")
    return models.EventMetadata(_identity(row, "id"), name, _text(row, "status", required=True))


def _attendee(value: object) -> models.AttendeeMetadata:
    row = _document(value)
    return models.AttendeeMetadata(
        _identity(row, "id"), _identity(row, "event_id"), _text(row, "status"), _text(row, "created")
    )


def _order(value: object) -> models.OrderMetadata:
    row = _document(value)
    return models.OrderMetadata(
        _identity(row, "id"),
        _identity(row, "event_id"),
        _text(row, "status", required=True),
        _text(row, "created"),
    )


def _ticket(value: object) -> models.TicketClassMetadata:
    row = _document(value)
    quantity = row.get("quantity_total")
    if quantity is None:
        quantity = 0
    if type(quantity) is not int or not 0 <= quantity <= 2**63 - 1:
        raise ValueError("Eventbrite ticket quantity is invalid")
    return models.TicketClassMetadata(
        _identity(row, "id"), _identity(row, "event_id"), _text(row, "name", required=True), quantity
    )


def _ticket_for_event(value: object, event_id: str) -> models.TicketClassMetadata:
    ticket = _ticket(value)
    if ticket.event_id != event_id:
        raise ValueError("Eventbrite returned a ticket class for a different event")
    return ticket


def _page_parts(
    value: object, field: str, decode: Callable[[object], _Row]
) -> tuple[tuple[_Row, ...], int, int]:
    row = _document(value)
    pagination = _pagination(row)
    items = row.get(field)
    if pagination is None or not isinstance(items, list):
        raise ValueError("Eventbrite page is invalid")
    return tuple(decode(item) for item in items), *pagination


def _attendees(value: object) -> models.AttendeesPage:
    return models.AttendeesPage(*_page_parts(value, "attendees", _attendee))


def _orders(value: object) -> models.OrdersPage:
    return models.OrdersPage(*_page_parts(value, "orders", _order))


def _tickets(value: object) -> models.TicketClassesPage:
    return models.TicketClassesPage(*_page_parts(value, "ticket_classes", _ticket))


def _event_path(event_id: str) -> str:
    return f"/events/{event_id}/"


def _ticket_path(event_id: str, ticket_id: str) -> str:
    return f"/events/{event_id}/ticket_classes/{ticket_id}/"


def _valid_name(value: str) -> bool:
    try:
        return isinstance(value, str) and bool(value.strip()) and len(value.encode()) <= 255
    except UnicodeEncodeError:
        return False


def _timestamp(value: str) -> tuple[datetime, str] | None:
    match = _UTC_TIMESTAMP.fullmatch(value)
    if not match:
        return None
    try:
        clock = datetime.fromisoformat(match[1])
    except ValueError:
        return None
    return clock, ((match[2] or "") + "000000000")[:9]


def _valid_schedule(input: models.CreateEventInput) -> bool:
    if not input.timezone or not re.fullmatch(r"[A-Z]{3}", input.currency):
        return False
    start, end = _timestamp(input.start_utc), _timestamp(input.end_utc)
    if start is None or end is None or end <= start:
        return False
    try:
        if input.timezone != "Local":
            ZoneInfo(input.timezone)
    except (ValueError, ZoneInfoNotFoundError):
        return False
    return True


class GetEventOperation(_Query[models.GetEventInput, models.EventMetadata]):
    """Read one event's ID, name, and status."""

    operation = "getEvent"
    contract = contracts.GET_EVENT_DEFINITION
    output = models.EventMetadata

    async def invoke(self, call: Call, input: models.GetEventInput) -> QueryAttempt[models.EventMetadata]:
        """Read one event's ID, name, and status."""
        if not _is_numeric_id(input.event_id):
            return self._defect()
        return await self._read(call, _event_path(input.event_id), _event, "found")


class PublishEventOperation(_EventChange[models.PublishEventInput]):
    """Publish a draft event; a retry checks its current status before sending again."""

    operation = "publishEvent"
    contract = contracts.PUBLISH_EVENT_DEFINITION

    async def invoke(
        self, call: Call, input: models.PublishEventInput
    ) -> MutationAttempt[models.EventMetadata]:
        """Publish a draft event; a retry checks its current status before sending again."""
        return await self._change_state(call, input.event_id, "publish", "published", "live")


class CreateEventOperation(_LimitedCreate[models.CreateEventInput, models.EventMetadata]):
    """Create one draft event in an organization."""

    operation = "createEvent"
    contract = contracts.CREATE_EVENT_DEFINITION
    output = models.EventMetadata
    branch = "created"

    async def invoke(
        self, call: Call, input: models.CreateEventInput
    ) -> MutationAttempt[models.EventMetadata]:
        """Create one draft event in an organization."""
        if (
            not _is_numeric_id(input.organization_id)
            or not _valid_name(input.name)
            or not _valid_schedule(input)
        ):
            return self._defect()
        payload = {
            "event": {
                "name": {"html": input.name.translate(_ESCAPE_HTML)},
                "start": {"utc": input.start_utc, "timezone": input.timezone},
                "end": {"utc": input.end_utc, "timezone": input.timezone},
                "currency": input.currency,
            }
        }
        return await self._create(
            call, f"/organizations/{input.organization_id}/events/", payload, _event, _event_path
        )


class CopyEventOperation(_LimitedCreate[models.CopyEventInput, models.EventMetadata]):
    """Copy an event into a new draft event with a new ID."""

    operation = "copyEvent"
    contract = contracts.COPY_EVENT_DEFINITION
    output = models.EventMetadata
    branch = "copied"

    async def invoke(self, call: Call, input: models.CopyEventInput) -> MutationAttempt[models.EventMetadata]:
        """Copy an event into a new draft event with a new ID."""
        if not _is_numeric_id(input.event_id):
            return self._defect()
        return await self._create(call, _event_path(input.event_id) + "copy/", None, _event, _event_path)


class UpdateEventOperation(_EventChange[models.UpdateEventInput]):
    """Replace one event's name with the requested text."""

    operation = "updateEvent"
    contract = contracts.UPDATE_EVENT_DEFINITION

    async def invoke(
        self, call: Call, input: models.UpdateEventInput
    ) -> MutationAttempt[models.EventMetadata]:
        """Replace one event's name with the requested text."""
        if not _is_numeric_id(input.event_id) or not _valid_name(input.name):
            return self._defect()
        path = _event_path(input.event_id)
        current = await self._read_event(call, path)
        if not isinstance(current, models.EventMetadata):
            return current
        if current.name == input.name:
            return self._success(call, "updated", current, current.id)
        payload = {"event": {"name": {"html": input.name.translate(_ESCAPE_HTML)}}}
        exchange = await self.client._request(call, "POST", path, payload)
        decision = self._classify(exchange)
        if decision is not None:
            return decision
        try:
            if _event(_decode(exchange.body)).id != input.event_id:
                raise ValueError("Eventbrite returned a different event")
        except ValueError:
            return self._retry(FailureKind.PROTOCOL, "Eventbrite update response was unconfirmed")
        current = await self._read_event(call, path)
        if not isinstance(current, models.EventMetadata) or current.name != input.name:
            return self._retry(FailureKind.AVAILABILITY, "Updated event name is not yet visible")
        return self._success(call, "updated", current, current.id)


class UnpublishEventOperation(_EventChange[models.UnpublishEventInput]):
    """Remove one live event from publication after checking its current status."""

    operation = "unpublishEvent"
    contract = contracts.UNPUBLISH_EVENT_DEFINITION

    async def invoke(
        self, call: Call, input: models.UnpublishEventInput
    ) -> MutationAttempt[models.EventMetadata]:
        """Remove one live event from publication after checking its current status."""
        return await self._change_state(call, input.event_id, "unpublish", "unpublished", "draft")


class CancelEventOperation(_EventChange[models.CancelEventInput]):
    """Cancel one event after checking its current status."""

    operation = "cancelEvent"
    contract = contracts.CANCEL_EVENT_DEFINITION

    async def invoke(
        self, call: Call, input: models.CancelEventInput
    ) -> MutationAttempt[models.EventMetadata]:
        """Cancel one event after checking its current status."""
        return await self._change_state(call, input.event_id, "cancel", "canceled", "canceled")


class DeleteEventOperation(_Mutation[models.DeleteEventInput, models.DeletedEvent]):
    """Delete an event, treating an already absent event as deleted."""

    operation = "deleteEvent"
    contract = contracts.DELETE_EVENT_DEFINITION
    output = models.DeletedEvent

    async def invoke(
        self, call: Call, input: models.DeleteEventInput
    ) -> MutationAttempt[models.DeletedEvent]:
        """Delete an event, treating an already absent event as deleted."""
        if not _is_numeric_id(input.event_id):
            return self._defect()
        exchange = await self.client._request(call, "DELETE", _event_path(input.event_id))
        if exchange.status != 204 and not (exchange.status == 404 and _definite_refusal(exchange)):
            decision = self._classify(exchange)
            if decision is not None:
                return decision
            if not _confirmed(exchange.body, "deleted"):
                return self._retry(FailureKind.PROTOCOL, "Eventbrite did not confirm deletion")
        return self._success(call, "deleted", models.DeletedEvent(input.event_id, True), input.event_id)


class ListAttendeesByEventOperation(_Query[models.ListAttendeesByEventInput, models.AttendeesPage]):
    """List one page of attendee identities and statuses for an event."""

    operation = "listAttendeesByEvent"
    contract = contracts.LIST_ATTENDEES_BY_EVENT_DEFINITION
    output = models.AttendeesPage

    async def invoke(
        self, call: Call, input: models.ListAttendeesByEventInput
    ) -> QueryAttempt[models.AttendeesPage]:
        """List one page of attendee identities and statuses for an event."""
        page = _page_number(input.page)
        if not _is_numeric_id(input.event_id) or page is None:
            return self._defect()
        return await self._read(
            call, f"/events/{input.event_id}/attendees/?page={page}", _attendees, "listed"
        )


class ListAttendeesByOrganizationOperation(
    _Query[models.ListAttendeesByOrganizationInput, models.AttendeesPage]
):
    """List one page of attendee identities and statuses across an organization."""

    operation = "listAttendeesByOrganization"
    contract = contracts.LIST_ATTENDEES_BY_ORGANIZATION_DEFINITION
    output = models.AttendeesPage

    async def invoke(
        self, call: Call, input: models.ListAttendeesByOrganizationInput
    ) -> QueryAttempt[models.AttendeesPage]:
        """List one page of attendee identities and statuses across an organization."""
        page = _page_number(input.page)
        if not _is_numeric_id(input.organization_id) or page is None:
            return self._defect()
        return await self._read(
            call, f"/organizations/{input.organization_id}/attendees/?page={page}", _attendees, "listed"
        )


class GetOrderOperation(_Query[models.GetOrderInput, models.OrderMetadata]):
    """Read one order's ID, event ID, status, and creation time without purchaser details."""

    operation = "getOrder"
    contract = contracts.GET_ORDER_DEFINITION
    output = models.OrderMetadata

    async def invoke(self, call: Call, input: models.GetOrderInput) -> QueryAttempt[models.OrderMetadata]:
        """Read one order's ID, event ID, status, and creation time without purchaser details."""
        if not _is_numeric_id(input.order_id):
            return self._defect()
        return await self._read(call, f"/orders/{input.order_id}/", _order, "found")


class ListOrdersByEventOperation(_Query[models.ListOrdersByEventInput, models.OrdersPage]):
    """List one page of order identities and statuses for an event."""

    operation = "listOrdersByEvent"
    contract = contracts.LIST_ORDERS_BY_EVENT_DEFINITION
    output = models.OrdersPage

    async def invoke(
        self, call: Call, input: models.ListOrdersByEventInput
    ) -> QueryAttempt[models.OrdersPage]:
        """List one page of order identities and statuses for an event."""
        page = _page_number(input.page)
        if not _is_numeric_id(input.event_id) or page is None:
            return self._defect()
        return await self._read(call, f"/events/{input.event_id}/orders/?page={page}", _orders, "listed")


class ListOrdersByOrganizationOperation(_Query[models.ListOrdersByOrganizationInput, models.OrdersPage]):
    """List one page of order identities and statuses across an organization."""

    operation = "listOrdersByOrganization"
    contract = contracts.LIST_ORDERS_BY_ORGANIZATION_DEFINITION
    output = models.OrdersPage

    async def invoke(
        self, call: Call, input: models.ListOrdersByOrganizationInput
    ) -> QueryAttempt[models.OrdersPage]:
        """List one page of order identities and statuses across an organization."""
        page = _page_number(input.page)
        if not _is_numeric_id(input.organization_id) or page is None:
            return self._defect()
        return await self._read(
            call, f"/organizations/{input.organization_id}/orders/?page={page}", _orders, "listed"
        )


class GetTicketClassOperation(_Query[models.GetTicketClassInput, models.TicketClassMetadata]):
    """Retrieve one ticket class identity, name, and quantity."""

    operation = "getTicketClass"
    contract = contracts.GET_TICKET_CLASS_DEFINITION
    output = models.TicketClassMetadata

    async def invoke(
        self, call: Call, input: models.GetTicketClassInput
    ) -> QueryAttempt[models.TicketClassMetadata]:
        """Retrieve one ticket class identity, name, and quantity."""
        if not _is_numeric_id(input.event_id) or not _is_numeric_id(input.ticket_class_id):
            return self._defect()
        return await self._read(call, _ticket_path(input.event_id, input.ticket_class_id), _ticket, "found")


class ListTicketClassesOperation(_Query[models.ListTicketClassesInput, models.TicketClassesPage]):
    """List one event's ticket classes with pagination."""

    operation = "listTicketClasses"
    contract = contracts.LIST_TICKET_CLASSES_DEFINITION
    output = models.TicketClassesPage

    async def invoke(
        self, call: Call, input: models.ListTicketClassesInput
    ) -> QueryAttempt[models.TicketClassesPage]:
        """List one event's ticket classes with pagination."""
        page = _page_number(input.page)
        if not _is_numeric_id(input.event_id) or page is None:
            return self._defect()
        return await self._read(
            call, f"/events/{input.event_id}/ticket_classes/?page={page}", _tickets, "listed"
        )


class UpdateTicketClassOperation(_Mutation[models.UpdateTicketClassInput, models.TicketClassMetadata]):
    """Replace one ticket class name and verify the change."""

    operation = "updateTicketClass"
    contract = contracts.UPDATE_TICKET_CLASS_DEFINITION
    output = models.TicketClassMetadata

    async def invoke(
        self, call: Call, input: models.UpdateTicketClassInput
    ) -> MutationAttempt[models.TicketClassMetadata]:
        """Replace one ticket class name and verify the change."""
        if not (
            _is_numeric_id(input.event_id)
            and _is_numeric_id(input.ticket_class_id)
            and _valid_name(input.name)
        ):
            return self._defect()
        path = _ticket_path(input.event_id, input.ticket_class_id)
        payload = {"ticket_class": {"name": input.name}}
        exchange = await self.client._request(call, "POST", path, payload)
        decision = self._classify(exchange)
        if decision is not None:
            return decision
        try:
            if _ticket(_decode(exchange.body)).id != input.ticket_class_id:
                raise ValueError("Eventbrite returned a different ticket class")
        except ValueError:
            return self._retry(FailureKind.PROTOCOL, "Eventbrite ticket class update was unconfirmed")
        exchange = await self.client._request(call, "GET", path)
        decision = self._classify(exchange)
        if decision is not None:
            return decision
        try:
            current = _ticket(_decode(exchange.body))
            if current.id != input.ticket_class_id or current.name != input.name:
                raise ValueError("Eventbrite ticket class does not match")
        except ValueError:
            return self._retry(FailureKind.PROTOCOL, "Updated ticket class name is not yet confirmed")
        return self._success(call, "updated", current, current.id)


class CreateTicketClassOperation(_LimitedCreate[models.CreateTicketClassInput, models.TicketClassMetadata]):
    """Create one free ticket class for an event with bounded duplicate sends."""

    operation = "createTicketClass"
    contract = contracts.CREATE_TICKET_CLASS_DEFINITION
    output = models.TicketClassMetadata
    branch = "created"

    async def invoke(
        self, call: Call, input: models.CreateTicketClassInput
    ) -> MutationAttempt[models.TicketClassMetadata]:
        """Create one free ticket class for an event with bounded duplicate sends."""
        if (
            not _is_numeric_id(input.event_id)
            or not _valid_name(input.name)
            or type(input.quantity_total) is not int
            or not 1 <= input.quantity_total <= 2**63 - 1
        ):
            return self._defect()
        payload = {"ticket_class": {"name": input.name, "quantity_total": input.quantity_total, "free": True}}
        return await self._create(
            call,
            _event_path(input.event_id) + "ticket_classes/",
            payload,
            lambda value: _ticket_for_event(value, input.event_id),
            lambda identity: _ticket_path(input.event_id, identity),
            read_decode=_ticket,
        )
