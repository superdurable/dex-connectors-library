# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Freshsales creation with persisted dispatch limits."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import date, datetime
from typing import TYPE_CHECKING

from dex_connectors.sdk import Call, FailureKind, MutationAttempt
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions, models
from .client import _ProviderResponse, _valid_contact_id
from .mutations import _definite_refusal, _Input, _Metadata, _Mutation, _note, _receipt, _valid_text
from .queries import _appointment, _contact_record, _crm_record, _object, _sales_activity

if TYPE_CHECKING:
    from .client import Client

_AMOUNT = re.compile(r"[0-9]{1,13}(?:\.[0-9]{1,2})?")
_TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})"
    r"(?:[.,]([0-9]+))?(Z|([+-])([0-9]{2}):([0-9]{2}))"
)


class _LimitedCreate(_Mutation[_Input, _Metadata]):
    async def _create(
        self,
        call: Call,
        path: str,
        envelope: str,
        fields: dict[str, object],
        decode: Callable[[object], _Metadata],
        *,
        has_read_back: bool = True,
    ) -> MutationAttempt[_Metadata]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._terminal("defect", FailureKind.LOCAL_DEFECT, "Freshsales dispatch fence unavailable")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, "Freshsales dispatch checkpoint is unreadable")
        resource_id = decision.marker.provider_id if decision.marker else ""
        if decision.kind == DecisionKind.READ_BACK_REQUIRED or (
            decision.kind == DecisionKind.READ_BACK_THEN_RESEND_ALLOWED and resource_id
        ):
            return await self._read_back(call, path, resource_id, envelope, decode, has_read_back)

        prior = decision.prior_send_upper_bound
        can_resend = prior + 1 < call.max_sends

        async def dispatch(_: datetime) -> _ProviderResponse:
            return await self._client._request(call, "POST", path, {envelope: fields})

        try:
            response = await fence.dispatch(dispatch)
        except (CheckpointError, InsufficientAttemptTimeError):
            return self._retry(FailureKind.AVAILABILITY, "Freshsales dispatch checkpoint is unavailable")
        except (DispatchNotAllowedError, TimeoutError):
            return self._uncertain(call, FailureKind.TRANSPORT, "Freshsales dispatch outcome is unknown")

        if response.error == "credential":
            if prior:
                return self._uncertain(
                    call, FailureKind.AUTHENTICATION, "Earlier Freshsales creation may have succeeded"
                )
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Freshsales no-send checkpoint is unavailable")
            return self._terminal(
                "defect", FailureKind.AUTHENTICATION, "Freshsales credentials are unavailable"
            )

        if response.status in (429, 503):
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Freshsales resend checkpoint is unavailable")
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Freshsales did not accept the request", response.retry_after)

        if response.status == 408 or response.status >= 500 or response.error == "request":
            return self._unconfirmed(call, can_resend, FailureKind.AVAILABILITY, response.retry_after)
        if not 200 <= response.status < 300:
            if not _definite_refusal(response):
                return self._unconfirmed(call, can_resend, FailureKind.AVAILABILITY, response.retry_after)
            if prior:
                return self._unconfirmed(
                    call, can_resend, FailureKind.PROVIDER_REJECTION, response.retry_after
                )
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Freshsales refusal checkpoint is unavailable")
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Freshsales rejected creation"
            )
        if response.error:
            return self._unconfirmed(call, can_resend, FailureKind.PROTOCOL)
        try:
            created = decode(_object(json.loads(response.body)).get(envelope))
        except ValueError:
            return self._unconfirmed(call, can_resend, FailureKind.PROTOCOL)
        resource_id = str(created.id)
        try:
            await fence.record_provider_id(resource_id)
        except (CheckpointError, DispatchNotAllowedError):
            pass  # The provider response already proves success.
        return self._succeeded(call, "created", created, resource_id)

    async def _read_back(
        self,
        call: Call,
        path: str,
        resource_id: str,
        envelope: str,
        decode: Callable[[object], _Metadata],
        has_read_back: bool,
    ) -> MutationAttempt[_Metadata]:
        if not _valid_contact_id(resource_id):
            return self._uncertain(call, FailureKind.PROTOCOL, "Freshsales read-back ID is unavailable")
        if not has_read_back:
            return self._uncertain(
                call, FailureKind.AVAILABILITY, "Freshsales has no read-back endpoint", resource_id
            )
        response = await self._client._request(call, "GET", f"{path}/{resource_id}")
        if response.error or response.status in (404, 429) or response.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY,
                "Created Freshsales resource is not yet readable",
                response.retry_after,
            )
        if response.status != 200:
            return self._uncertain(
                call, FailureKind.PROVIDER_REJECTION, "Freshsales read-back was rejected", resource_id
            )
        try:
            value = decode(_object(json.loads(response.body)).get(envelope))
            if str(value.id) == resource_id:
                return self._succeeded(call, "created", value, resource_id)
        except ValueError:
            pass  # A malformed lookup cannot confirm the saved ID.
        return self._uncertain(call, FailureKind.PROTOCOL, "Freshsales read-back did not match", resource_id)

    def _unconfirmed(
        self, call: Call, can_resend: bool, kind: FailureKind, delay: float = 0
    ) -> MutationAttempt[_Metadata]:
        message = "Freshsales creation outcome is unknown"
        if can_resend:
            return self._retry(kind, message, delay)
        return self._uncertain(call, kind, message)

    def _uncertain(
        self, call: Call, kind: FailureKind, message: str, resource_id: str = ""
    ) -> MutationAttempt[_Metadata]:
        return MutationAttempt.uncertain(
            self._empty(), self._failure(kind, message), _receipt(call, resource_id)
        )


def _valid_target(target_type: str, target_id: str) -> bool:
    return target_type in ("Contact", "SalesAccount", "Deal") and _valid_contact_id(target_id)


def _instant(value: str) -> tuple[int, int] | None:
    parts = _TIMESTAMP.fullmatch(value)
    if parts is None:
        return None
    year, month, day, hour, minute, second = (int(parts[index]) for index in range(1, 7))
    if hour > 23 or minute > 59 or second > 59:
        return None
    try:
        # Year zero shares year 400’s leap-year calendar.
        ordinal = date(year or 400, month, day).toordinal() - (0 if year else 146097)
    except ValueError:
        return None
    offset = 0
    if parts[8] != "Z":
        offset_hours, offset_minutes = int(parts[10]), int(parts[11])
        if offset_hours > 24 or offset_minutes > 60:
            return None
        offset = (offset_hours * 60 + offset_minutes) * (-1 if parts[9] == "-" else 1)
    seconds = ((ordinal * 24 + hour) * 60 + minute - offset) * 60 + second
    return seconds, int((parts[7] or "").ljust(9, "0")[:9])


def _valid_time_range(start: str, end: str) -> bool:
    first, last = _instant(start), _instant(end)
    return first is not None and last is not None and first < last


class CreateContactOperation(_LimitedCreate[models.CreateContactInput, models.ContactMetadata]):
    """Create a contact with bounded duplicate sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_CONTACT_DEFINITION, models.ContactMetadata)

    async def invoke(
        self, call: Call, input: models.CreateContactInput
    ) -> MutationAttempt[models.ContactMetadata]:
        """Validate the creation input and dispatch within the send cap."""
        if (
            not _valid_text(input.last_name)
            or len(input.first_name.encode("utf-8")) > 255
            or len(input.email_address.encode("utf-8")) > 320
        ):
            return self._invalid()
        fields: dict[str, object] = {
            "first_name": input.first_name,
            "last_name": input.last_name,
            "email": input.email_address,
        }
        return await self._create(call, "/contacts", "contact", fields, _contact_record)


class CreateAccountOperation(_LimitedCreate[models.CreateAccountInput, models.CRMRecordMetadata]):
    """Create a sales account with bounded duplicate sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_ACCOUNT_DEFINITION, models.CRMRecordMetadata)

    async def invoke(
        self, call: Call, input: models.CreateAccountInput
    ) -> MutationAttempt[models.CRMRecordMetadata]:
        """Validate the creation input and dispatch within the send cap."""
        if not _valid_text(input.name):
            return self._invalid()
        fields: dict[str, object] = {"name": input.name}
        return await self._create(call, "/sales_accounts", "sales_account", fields, _crm_record)


class CreateDealOperation(_LimitedCreate[models.CreateDealInput, models.CRMRecordMetadata]):
    """Create a deal with amount and sales account, with bounded duplicate sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_DEAL_DEFINITION, models.CRMRecordMetadata)

    async def invoke(
        self, call: Call, input: models.CreateDealInput
    ) -> MutationAttempt[models.CRMRecordMetadata]:
        """Validate the creation input and dispatch within the send cap."""
        if (
            not _valid_text(input.name)
            or _AMOUNT.fullmatch(input.amount) is None
            or not _valid_contact_id(input.sales_account_id)
        ):
            return self._invalid()
        try:
            amount = json.loads(input.amount)
        except ValueError:
            return self._terminal(
                "defect", FailureKind.LOCAL_DEFECT, "Freshsales deal amount cannot be encoded"
            )
        fields: dict[str, object] = {
            "name": input.name,
            "amount": amount,
            "sales_account_id": int(input.sales_account_id),
        }
        return await self._create(call, "/deals", "deal", fields, _crm_record)


class CreateNoteOperation(_LimitedCreate[models.CreateNoteInput, models.NoteMetadata]):
    """Create a note on a contact, sales account, or deal with bounded duplicate sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_NOTE_DEFINITION, models.NoteMetadata)

    async def invoke(self, call: Call, input: models.CreateNoteInput) -> MutationAttempt[models.NoteMetadata]:
        """Validate the creation input and dispatch within the send cap."""
        if not _valid_text(input.description, 10_000) or not _valid_target(
            input.target_type, input.target_id
        ):
            return self._invalid()
        fields: dict[str, object] = {
            "description": input.description,
            "targetable_type": input.target_type,
            "targetable_id": int(input.target_id),
        }
        return await self._create(call, "/notes", "note", fields, _note, has_read_back=False)


class CreateAppointmentOperation(_LimitedCreate[models.CreateAppointmentInput, models.AppointmentMetadata]):
    """Create an appointment with bounded duplicate sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_APPOINTMENT_DEFINITION, models.AppointmentMetadata)

    async def invoke(
        self, call: Call, input: models.CreateAppointmentInput
    ) -> MutationAttempt[models.AppointmentMetadata]:
        """Validate the creation input and dispatch within the send cap."""
        if (
            not _valid_text(input.title)
            or not _valid_time_range(input.from_date, input.end_date)
            or not _valid_target(input.target_type, input.target_id)
        ):
            return self._invalid()
        fields: dict[str, object] = {
            "title": input.title,
            "from_date": input.from_date,
            "end_date": input.end_date,
            "targetable_type": input.target_type,
            "targetable_id": int(input.target_id),
        }
        return await self._create(call, "/appointments", "appointment", fields, _appointment)


class CreateSalesActivityOperation(
    _LimitedCreate[models.CreateSalesActivityInput, models.SalesActivityMetadata]
):
    """Create a sales activity with bounded duplicate sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_SALES_ACTIVITY_DEFINITION, models.SalesActivityMetadata)

    async def invoke(
        self, call: Call, input: models.CreateSalesActivityInput
    ) -> MutationAttempt[models.SalesActivityMetadata]:
        """Validate the creation input and dispatch within the send cap."""
        if (
            not _valid_text(input.title)
            or not _valid_time_range(input.start_date, input.end_date)
            or not _valid_target(input.target_type, input.target_id)
            or not _valid_contact_id(input.owner_id)
            or not _valid_contact_id(input.activity_type_id)
        ):
            return self._invalid()
        fields: dict[str, object] = {
            "title": input.title,
            "start_date": input.start_date,
            "end_date": input.end_date,
            "targetable_type": input.target_type,
            "targetable_id": int(input.target_id),
            "owner_id": int(input.owner_id),
            "sales_activity_type_id": int(input.activity_type_id),
        }
        return await self._create(call, "/sales_activities", "sales_activity", fields, _sales_activity)
