# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Calendar management and bounded deletion through Microsoft Graph."""

from collections.abc import Callable
from datetime import datetime
from functools import partial
from typing import Any, TypeVar

from dex_connectors.sdk import (
    Call,
    CallID,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import read_error_tokens
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions
from .client import (
    _DEFINITE_REFUSAL_STATUSES,
    ERROR_CODE,
    Client,
    Credentials,
    GraphResponse,
    RequestFailure,
    _calendar_path,
    _classification,
    _failure,
    _page_link,
    _path_escape,
    _response_json,
)
from .models import (
    Calendar,
    CreateCalendarInput,
    DeleteCalendarInput,
    DeleteCalendarOutput,
    DeleteEventInput,
    DeleteEventOutput,
    GetCalendarInput,
    ListCalendarsInput,
    ListCalendarsOutput,
    UpdateCalendarInput,
)

_Output = TypeVar("_Output")
_SELECT = {"$select": "id,name,canEdit"}


class ListCalendarsOperation:
    """Read a bounded calendar page and return its validated continuation link."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated list contract."""
        return definitions.LIST_CALENDARS_DEFINITION

    async def invoke(self, call: Call, input: ListCalendarsInput) -> QueryAttempt[ListCalendarsOutput]:
        """Read one page with a default size of fifty calendars."""
        operation = "listCalendars"
        empty = ListCalendarsOutput()
        try:
            if type(input.page_size) is not int or not 0 <= input.page_size <= 100:
                raise ValueError("pageSize must be 1 through 100, or zero for the default")
            if input.page_token:
                _page_link(input.page_token, "/calendars")
        except ValueError:
            return _query_failure(
                operation, "defect", empty, FailureKind.VALIDATION, "pageSize or pageToken is invalid"
            )
        size = input.page_size or 50
        request = await _read_calendars(
            self.client,
            call,
            operation,
            empty,
            "/calendars",
            {**_SELECT, "$top": str(size)},
            next_link=input.page_token,
        )
        if isinstance(request, QueryAttempt):
            return request
        receipt = self.client.receipt(call, request)
        if not 200 <= request.status < 300:
            return _classify_read(operation, request, empty, receipt)
        try:
            page = _response_json(request)
            values = _field(page, "value")
            next_link = _field(page, "@odata.nextlink")
            if not isinstance(values, list) or len(values) > size:
                raise ValueError("invalid calendar page")
            if next_link is not None and not isinstance(next_link, str):
                raise ValueError("invalid continuation link")
            if next_link:
                _page_link(next_link, "/calendars")
            calendars = tuple(_decode_calendar(value) for value in values)
        except (ValueError, TypeError, RecursionError):
            return _query_failure(
                operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "provider returned invalid calendar page",
                receipt,
            )
        return QueryAttempt.branch_result("listed", ListCalendarsOutput(calendars, next_link or ""), receipt)


class GetCalendarOperation:
    """Read calendar identity and editability by Graph ID."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated read contract."""
        return definitions.GET_CALENDAR_DEFINITION

    async def invoke(self, call: Call, input: GetCalendarInput) -> QueryAttempt[Calendar]:
        """Require the response to identify the requested calendar."""
        operation = "getCalendar"
        empty = Calendar()
        if not _valid_identifier(input.calendar_id):
            return _query_failure(operation, "defect", empty, FailureKind.VALIDATION, "calendarId is invalid")
        request = await _read_calendars(
            self.client, call, operation, empty, _calendar_path("", input.calendar_id), _SELECT
        )
        if isinstance(request, QueryAttempt):
            return request
        receipt = self.client.receipt(call, request, input.calendar_id)
        if request.status in (404, 410):
            return _query_failure(
                operation, "notFound", empty, FailureKind.NOT_FOUND, "calendar was not found", receipt
            )
        if not 200 <= request.status < 300:
            return _classify_read(operation, request, empty, receipt)
        try:
            calendar = _decode_calendar(_response_json(request))
            if calendar.id != input.calendar_id:
                raise ValueError("calendar identity does not match")
        except (ValueError, TypeError, RecursionError):
            return _query_failure(
                operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "provider returned invalid calendar metadata",
                receipt,
            )
        return QueryAttempt.branch_result("found", calendar, receipt)


class CreateCalendarOperation:
    """Create a calendar with a durable bound on possible sends."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated create contract."""
        return definitions.CREATE_CALENDAR_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateCalendarInput) -> IdempotencyKey:
        """Use the stable Dex call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateCalendarInput) -> MutationAttempt[Calendar]:
        """Confirm a create response or stop at the possible-send cap."""
        operation = "createCalendar"
        empty = Calendar()
        if not _valid_name(input.name):
            return _mutation_failure(
                operation, "defect", empty, FailureKind.VALIDATION, "name must be 1 to 255 UTF-8 bytes"
            )
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _mutation_failure(
                operation,
                "defect",
                empty,
                FailureKind.LOCAL_DEFECT,
                "calendar dispatch checkpoint is invalid",
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                _failure(
                    operation, FailureKind.LOCAL_DEFECT, "calendar dispatch checkpoint could not be read"
                )
            )
        try:
            credentials, root = await self.client.resolve_credentials(call, operation)
        except RequestFailure as error:
            if error.kind == FailureKind.AVAILABILITY or decision.prior_send_upper_bound:
                return MutationAttempt.retry(_failure(operation, error.kind, str(error)))
            return _mutation_failure(operation, "defect", empty, error.kind, str(error))
        path = root + "/calendars"
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            await self._look_up_name(call, credentials, path, input.name)
            return MutationAttempt.uncertain(
                empty,
                _failure(
                    operation,
                    FailureKind.TRANSPORT,
                    "calendar create send cap was reached without confirmation",
                ),
                Receipt(),
            )
        try:
            response = await fence.dispatch(partial(self._send, call, credentials, path, input.name))
        except (
            CheckpointError,
            DispatchNotAllowedError,
            InsufficientAttemptTimeError,
            RequestFailure,
            TimeoutError,
        ):
            return MutationAttempt.retry(
                _failure(operation, FailureKind.TRANSPORT, "calendar creation outcome is unknown")
            )
        if response.status == 201:
            try:
                calendar = _decode_calendar(_response_json(response))
                if calendar.name != input.name:
                    raise ValueError("calendar name does not match")
            except (ValueError, TypeError, RecursionError):
                return MutationAttempt.retry(
                    _failure(operation, FailureKind.PROTOCOL, "provider returned invalid calendar metadata")
                )
            return MutationAttempt.branch_result(
                "created", calendar, self.client.receipt(call, response, calendar.id)
            )
        return await _classify_create(self.client, call, fence, response, decision.prior_send_upper_bound)

    async def _send(
        self, call: Call, credentials: Credentials, path: str, name: str, deadline: datetime
    ) -> GraphResponse:
        return await self.client.send(call, credentials, "POST", path, payload={"name": name})

    async def _look_up_name(self, call: Call, credentials: Credentials, path: str, name: str) -> None:
        try:
            await self.client.send(
                call,
                credentials,
                "GET",
                path,
                {
                    "$select": "id,name",
                    "$filter": "name eq '" + name.replace("'", "''") + "'",
                },
            )
        except RequestFailure:
            # A calendar name alone cannot confirm which request created it.
            pass


class UpdateCalendarOperation:
    """Apply an absolute calendar name by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated update contract."""
        return definitions.UPDATE_CALENDAR_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateCalendarInput) -> IdempotencyKey:
        """Use the stable Dex call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpdateCalendarInput) -> MutationAttempt[Calendar]:
        """Verify the provider returned the requested ID and name."""
        operation = "updateCalendar"
        empty = Calendar()
        if not _valid_identifier(input.calendar_id) or not _valid_name(input.name):
            return _mutation_failure(
                operation, "defect", empty, FailureKind.VALIDATION, "calendarId or name is invalid"
            )
        request = await _write_request(
            self.client,
            call,
            operation,
            "PATCH",
            _calendar_path("", input.calendar_id),
            empty,
            {"name": input.name},
        )
        if isinstance(request, MutationAttempt):
            return request
        receipt = self.client.receipt(call, request, input.calendar_id)
        if request.status == 404 and _has_error_code(request):
            return _mutation_failure(
                operation, "notFound", empty, FailureKind.NOT_FOUND, "calendar was not found", receipt
            )
        if not 200 <= request.status < 300:
            return _classify_write(operation, request, empty, receipt)
        try:
            calendar = _decode_calendar(_response_json(request))
            if calendar.id != input.calendar_id or calendar.name != input.name:
                raise ValueError("calendar identity or name does not match")
        except (ValueError, TypeError, RecursionError):
            return MutationAttempt.retry(
                _failure(operation, FailureKind.PROTOCOL, "provider returned invalid calendar metadata")
            )
        return MutationAttempt.branch_result("updated", calendar, receipt)


class DeleteCalendarOperation:
    """Delete a non-default calendar or confirm it is already absent."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated delete contract."""
        return definitions.DELETE_CALENDAR_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteCalendarInput) -> IdempotencyKey:
        """Use the stable Dex call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteCalendarInput) -> MutationAttempt[DeleteCalendarOutput]:
        """Request deletion by calendar ID."""
        return await _delete_resource(
            self.client, call, "deleteCalendar", "calendars", input.calendar_id, DeleteCalendarOutput
        )


class DeleteEventOperation:
    """Delete an event or occurrence. Graph may notify attendees."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated delete contract."""
        return definitions.DELETE_EVENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteEventInput) -> IdempotencyKey:
        """Use the stable Dex call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteEventInput) -> MutationAttempt[DeleteEventOutput]:
        """Delete by event ID or confirm the event is already absent."""
        return await _delete_resource(
            self.client, call, "deleteEvent", "events", input.event_id, DeleteEventOutput
        )


async def _read_calendars(
    client: Client,
    call: Call,
    operation: str,
    empty: _Output,
    path: str,
    query: dict[str, str],
    *,
    next_link: str = "",
) -> GraphResponse | QueryAttempt[_Output]:
    try:
        credentials, root = await client.resolve_credentials(call, operation)
    except RequestFailure as error:
        return _query_failure(operation, "defect", empty, error.kind, str(error))
    try:
        return await client.send(
            call, credentials, "GET", root + path, None if next_link else query, next_link=next_link
        )
    except RequestFailure as error:
        if error.kind == FailureKind.RESPONSE_TOO_LARGE:
            return _query_failure(
                operation,
                "invalidResponse",
                empty,
                error.kind,
                str(error),
                client.receipt(call, error.response),
            )
        if error.kind == FailureKind.LOCAL_DEFECT:
            return _query_failure(operation, "defect", empty, error.kind, str(error))
        return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT, "provider request failed"))


async def _write_request(
    client: Client,
    call: Call,
    operation: str,
    method: str,
    path: str,
    empty: _Output,
    payload: object = None,
) -> GraphResponse | MutationAttempt[_Output]:
    try:
        credentials, root = await client.resolve_credentials(call, operation)
    except RequestFailure as error:
        if error.kind == FailureKind.AVAILABILITY:
            return MutationAttempt.retry(_failure(operation, error.kind, str(error)))
        return _mutation_failure(operation, "defect", empty, error.kind, str(error))
    try:
        return await client.send(call, credentials, method, root + path, payload=payload)
    except RequestFailure as error:
        if error.kind == FailureKind.LOCAL_DEFECT:
            return _mutation_failure(operation, "defect", empty, error.kind, str(error))
        return MutationAttempt.retry(
            _failure(operation, FailureKind.TRANSPORT, "provider write outcome is unknown")
        )


async def _delete_resource(
    client: Client,
    call: Call,
    operation: str,
    resource: str,
    identifier: str,
    output: Callable[[str], _Output],
) -> MutationAttempt[_Output]:
    empty = output("")
    if not _valid_identifier(identifier):
        return _mutation_failure(operation, "defect", empty, FailureKind.VALIDATION, "resource ID is invalid")
    request = await _write_request(
        client, call, operation, "DELETE", f"/{resource}/{_path_escape(identifier)}", empty
    )
    if isinstance(request, MutationAttempt):
        return request
    receipt = client.receipt(call, request, identifier)
    if request.status in (204, 404):
        return MutationAttempt.branch_result("deleted", output(identifier), receipt)
    return _classify_write(operation, request, empty, receipt)


async def _classify_create(
    client: Client,
    call: Call,
    fence: Fence,
    response: GraphResponse,
    prior: int,
) -> MutationAttempt[Calendar]:
    operation = "createCalendar"
    retry, kind, message, delay = _classification(response.status, response.body, response.headers)
    deferred = response.status in (429, 503)
    refusal = not retry and not prior and _is_definite_refusal(response)
    if deferred or refusal:
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return MutationAttempt.retry(
                _failure(
                    operation, FailureKind.AVAILABILITY, "calendar refusal checkpoint could not be recorded"
                )
            )
    if refusal:
        return _mutation_failure(
            operation, "providerRejected", Calendar(), kind, message, client.receipt(call, response)
        )
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _classify_read(
    operation: str,
    response: GraphResponse,
    empty: _Output,
    receipt: Receipt,
) -> QueryAttempt[_Output]:
    retry, kind, message, delay = _classification(response.status, response.body, response.headers)
    if retry:
        return QueryAttempt.retry(_failure(operation, kind, message), delay)
    return _query_failure(operation, "providerRejected", empty, kind, message, receipt)


def _classify_write(
    operation: str,
    response: GraphResponse,
    empty: _Output,
    receipt: Receipt,
) -> MutationAttempt[_Output]:
    retry, kind, message, delay = _classification(response.status, response.body, response.headers)
    if retry or not _is_definite_refusal(response):
        return MutationAttempt.retry(_failure(operation, kind, message), delay)
    return _mutation_failure(operation, "providerRejected", empty, kind, message, receipt)


def _query_failure(
    operation: str,
    branch: str,
    empty: _Output,
    kind: FailureKind,
    message: str,
    receipt: Receipt | None = None,
) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(branch, empty, receipt or Receipt(), _failure(operation, kind, message))


def _mutation_failure(
    operation: str,
    branch: str,
    empty: _Output,
    kind: FailureKind,
    message: str,
    receipt: Receipt | None = None,
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(
        branch, empty, receipt or Receipt(), _failure(operation, kind, message)
    )


def _is_definite_refusal(response: GraphResponse) -> bool:
    return response.status in _DEFINITE_REFUSAL_STATUSES and _has_error_code(response)


def _has_error_code(response: GraphResponse) -> bool:
    return any(ERROR_CODE.fullmatch(token) for token in read_error_tokens(response.body, ("/error/code",)))


def _field(document: Any, name: str) -> object:
    result: object = None
    if isinstance(document, dict):
        for key, value in document.items():
            if key.lower() == name:
                result = value
    return result


def _decode_calendar(document: Any) -> Calendar:
    identifier, name, can_edit = (_field(document, key) for key in ("id", "name", "canedit"))
    if not isinstance(identifier, str) or not identifier or not isinstance(name, str) or not name.strip():
        raise ValueError("incomplete calendar metadata")
    if can_edit is not None and type(can_edit) is not bool:
        raise ValueError("invalid calendar permissions")
    return Calendar(identifier, name, can_edit or False)


def _valid_identifier(value: str) -> bool:
    return bool(value) and value == value.strip()


def _valid_name(value: str) -> bool:
    try:
        return _valid_identifier(value) and 1 <= len(value.encode()) <= 255
    except UnicodeEncodeError:
        return False
