# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Repeat-safe Freshsales CRM updates and deletions."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Generic, Protocol, TypeVar

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    Receipt,
)

from ._generated import definitions, models
from .client import _ProviderResponse, _valid_contact_id
from .queries import (
    _appointment,
    _contact_record,
    _crm_record,
    _object,
    _positive_id,
    _sales_activity,
    _wire_text,
)

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


class _Record(Protocol):
    @property
    def id(self) -> int: ...


_Metadata = TypeVar("_Metadata", bound=_Record)


class _Mutation(Generic[_Input, _Output]):
    def __init__(self, client: Client, definition: MutationDefinition, empty: Callable[[], _Output]) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Use the logical call ID across write attempts."""
        return IdempotencyKey(call_id)

    def _invalid(self) -> MutationAttempt[_Output]:
        return self._terminal("defect", FailureKind.VALIDATION, "Freshsales write input is invalid")

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "freshsales", self._definition.operation.operation_id, message)

    def _classify_temporary(self, response: _ProviderResponse) -> MutationAttempt[_Output] | None:
        if response.error == "credential":
            return self._terminal(
                "defect", FailureKind.AUTHENTICATION, "Freshsales credentials are unavailable"
            )
        if response.status == 429:
            return self._retry(
                FailureKind.RATE_LIMIT, "Freshsales rate limited the write", response.retry_after
            )
        if response.status == 408 or response.status >= 500 or response.error == "request":
            return self._retry(
                FailureKind.AVAILABILITY, "Freshsales write outcome is unknown", response.retry_after
            )
        return None

    def _succeeded(
        self, call: Call, branch: str, output: _Output, resource_id: str
    ) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, output, _receipt(call, resource_id))


def _receipt(call: Call, resource_id: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider="freshsales",
        provider_object_id=resource_id,
        observed_at=datetime.now(UTC),
    )


class _Update(_Mutation[_Input, _Metadata]):
    async def _update(
        self,
        call: Call,
        path: str,
        record_id: str,
        envelope: str,
        changes: dict[str, str],
        decode: Callable[[object], _Metadata],
        confirms: Callable[[_Metadata, _Metadata], bool],
        *,
        check_requested_id: bool = False,
        read_back: bool = True,
        not_found_kind: FailureKind = FailureKind.NOT_FOUND,
        oversized_kind: FailureKind = FailureKind.TRANSPORT,
    ) -> MutationAttempt[_Metadata]:
        response = await self._client._request(call, "PUT", path, {envelope: changes})
        decision = self._classify_update(response, not_found_kind, oversized_kind)
        if decision is not None:
            return decision
        try:
            updated = decode(_object(json.loads(response.body)).get(envelope))
            if check_requested_id and str(updated.id) != record_id:
                raise ValueError("Freshsales acknowledged a different record")
        except ValueError:
            return self._retry(FailureKind.PROTOCOL, "Freshsales update acknowledgement is invalid")

        if read_back:
            response = await self._client._request(call, "GET", path)
            decision = self._classify_update(response, not_found_kind, oversized_kind)
            if decision is not None:
                return decision
        try:
            confirmed = decode(_object(json.loads(response.body)).get(envelope)) if read_back else updated
            if confirms(updated, confirmed):
                return self._succeeded(
                    call, "updated", confirmed, record_id if check_requested_id else str(confirmed.id)
                )
        except ValueError:
            pass  # A malformed lookup cannot verify the update.
        return self._retry(FailureKind.PROTOCOL, "Freshsales update has not been confirmed")

    def _classify_update(
        self, response: _ProviderResponse, not_found_kind: FailureKind, oversized_kind: FailureKind
    ) -> MutationAttempt[_Metadata] | None:
        decision = self._classify_temporary(response)
        if decision is not None:
            return decision
        if response.status != 200:
            if not _definite_refusal(response):
                return self._retry(
                    FailureKind.AVAILABILITY,
                    "Freshsales update response does not prove refusal",
                    response.retry_after,
                )
            if response.status == 404:
                return self._terminal("notFound", not_found_kind, "Freshsales did not find the record")
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Freshsales rejected the update"
            )
        if response.error:
            kind = oversized_kind if response.error == "oversized" else FailureKind.TRANSPORT
            return self._retry(kind, "Freshsales update response could not be read")
        return None


class _Delete(_Mutation[_Input, _Output]):
    async def _delete(
        self,
        call: Call,
        path: str,
        record_id: str,
        confirms: Callable[[str], _Output],
    ) -> MutationAttempt[_Output]:
        response = await self._client._request(call, "DELETE", path)
        decision = self._classify_temporary(response)
        if decision is not None:
            return decision
        if response.status == 204 or (response.status == 404 and _definite_refusal(response)):
            return self._succeeded(call, "deleted", confirms(record_id), record_id)
        if response.status != 200:
            if not _definite_refusal(response):
                return self._retry(
                    FailureKind.AVAILABILITY, "Freshsales deletion is unconfirmed", response.retry_after
                )
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Freshsales rejected deletion"
            )
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Freshsales deletion response could not be read")
        try:
            if json.loads(response.body) is True:
                return self._succeeded(call, "deleted", confirms(record_id), record_id)
        except ValueError:
            pass  # An invalid response cannot confirm deletion.
        return self._retry(FailureKind.PROTOCOL, "Freshsales deletion is unconfirmed")


def _definite_refusal(response: _ProviderResponse) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        answer = {key.lower(): value for key, value in _object(json.loads(response.body)).items()}
        error = {key.lower(): value for key, value in _object(answer.get("errors")).items()}
        return answer.get("id") is None and bool(
            _wire_text(error, "code", required=True) and _wire_text(error, "message", required=True)
        )
    except ValueError:
        return False


def _valid_text(value: str, max_bytes: int = 255) -> bool:
    return bool(value.strip()) and len(value.encode("utf-8")) <= max_bytes


def _note(raw: object) -> models.NoteMetadata:
    record = _object(raw)
    return models.NoteMetadata(_positive_id(record), _wire_text(record, "description"))


class UpdateContactOperation(_Update[models.UpdateContactInput, models.ContactMetadata]):
    """Replace one contact's first and last names."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_CONTACT_DEFINITION, models.ContactMetadata)

    async def invoke(
        self, call: Call, input: models.UpdateContactInput
    ) -> MutationAttempt[models.ContactMetadata]:
        """Validate input and send the Freshsales write."""
        record_id = input.contact_id
        if (
            not _valid_contact_id(record_id)
            or not _valid_text(input.last_name)
            or len(input.first_name.encode("utf-8")) > 255
        ):
            return self._invalid()
        return await self._update(
            call,
            f"/contacts/{record_id}",
            record_id,
            "contact",
            {"first_name": input.first_name, "last_name": input.last_name},
            _contact_record,
            lambda _, confirmed: (
                confirmed.first_name == input.first_name and confirmed.last_name == input.last_name
            ),
            check_requested_id=True,
            oversized_kind=FailureKind.RESPONSE_TOO_LARGE,
        )


class DeleteContactOperation(_Delete[models.DeleteContactInput, models.DeletedContact]):
    """Delete a contact by ID; a missing contact is already deleted."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_CONTACT_DEFINITION, models.DeletedContact)

    async def invoke(
        self, call: Call, input: models.DeleteContactInput
    ) -> MutationAttempt[models.DeletedContact]:
        """Validate input and send the Freshsales write."""
        record_id = input.contact_id
        if not _valid_contact_id(record_id):
            return self._invalid()
        return await self._delete(
            call, f"/contacts/{record_id}", record_id, lambda identity: models.DeletedContact(identity, True)
        )


class UpdateAccountOperation(_Update[models.UpdateAccountInput, models.CRMRecordMetadata]):
    """Replace one sales account name."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_ACCOUNT_DEFINITION, models.CRMRecordMetadata)

    async def invoke(
        self, call: Call, input: models.UpdateAccountInput
    ) -> MutationAttempt[models.CRMRecordMetadata]:
        """Validate input and send the Freshsales write."""
        record_id = input.account_id
        if not _valid_contact_id(record_id) or not _valid_text(input.name):
            return self._invalid()
        return await self._update(
            call,
            f"/sales_accounts/{record_id}",
            record_id,
            "sales_account",
            {"name": input.name},
            _crm_record,
            lambda updated, confirmed: confirmed.id == updated.id and confirmed.name == input.name,
        )


class DeleteAccountOperation(_Delete[models.DeleteAccountInput, models.DeletedCRMRecord]):
    """Delete one sales account without deleting associated contacts or deals."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_ACCOUNT_DEFINITION, models.DeletedCRMRecord)

    async def invoke(
        self, call: Call, input: models.DeleteAccountInput
    ) -> MutationAttempt[models.DeletedCRMRecord]:
        """Validate input and send the Freshsales write."""
        record_id = input.account_id
        if not _valid_contact_id(record_id):
            return self._invalid()
        return await self._delete(
            call,
            f"/sales_accounts/{record_id}",
            record_id,
            lambda identity: models.DeletedCRMRecord(int(identity), True),
        )


class UpdateDealOperation(_Update[models.UpdateDealInput, models.CRMRecordMetadata]):
    """Replace one deal name."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_DEAL_DEFINITION, models.CRMRecordMetadata)

    async def invoke(
        self, call: Call, input: models.UpdateDealInput
    ) -> MutationAttempt[models.CRMRecordMetadata]:
        """Validate input and send the Freshsales write."""
        record_id = input.deal_id
        if not _valid_contact_id(record_id) or not _valid_text(input.name):
            return self._invalid()
        return await self._update(
            call,
            f"/deals/{record_id}",
            record_id,
            "deal",
            {"name": input.name},
            _crm_record,
            lambda updated, confirmed: confirmed.id == updated.id and confirmed.name == input.name,
        )


class DeleteDealOperation(_Delete[models.DeleteDealInput, models.DeletedCRMRecord]):
    """Delete one deal by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_DEAL_DEFINITION, models.DeletedCRMRecord)

    async def invoke(
        self, call: Call, input: models.DeleteDealInput
    ) -> MutationAttempt[models.DeletedCRMRecord]:
        """Validate input and send the Freshsales write."""
        record_id = input.deal_id
        if not _valid_contact_id(record_id):
            return self._invalid()
        return await self._delete(
            call,
            f"/deals/{record_id}",
            record_id,
            lambda identity: models.DeletedCRMRecord(int(identity), True),
        )


class UpdateNoteOperation(_Update[models.UpdateNoteInput, models.NoteMetadata]):
    """Replace the text of an existing note."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_NOTE_DEFINITION, models.NoteMetadata)

    async def invoke(self, call: Call, input: models.UpdateNoteInput) -> MutationAttempt[models.NoteMetadata]:
        """Validate input and send the Freshsales write."""
        record_id = input.note_id
        if not _valid_contact_id(record_id) or not _valid_text(input.description, 10_000):
            return self._invalid()
        return await self._update(
            call,
            f"/notes/{record_id}",
            record_id,
            "note",
            {"description": input.description},
            _note,
            lambda updated, confirmed: (
                confirmed.id == updated.id and confirmed.description == input.description
            ),
            check_requested_id=True,
            not_found_kind=FailureKind.PROVIDER_REJECTION,
            read_back=False,
        )


class DeleteNoteOperation(_Delete[models.DeleteNoteInput, models.DeletedCRMRecord]):
    """Delete one note by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_NOTE_DEFINITION, models.DeletedCRMRecord)

    async def invoke(
        self, call: Call, input: models.DeleteNoteInput
    ) -> MutationAttempt[models.DeletedCRMRecord]:
        """Validate input and send the Freshsales write."""
        record_id = input.note_id
        if not _valid_contact_id(record_id):
            return self._invalid()
        return await self._delete(
            call,
            f"/notes/{record_id}",
            record_id,
            lambda identity: models.DeletedCRMRecord(int(identity), True),
        )


class UpdateAppointmentOperation(_Update[models.UpdateAppointmentInput, models.AppointmentMetadata]):
    """Replace an appointment title."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_APPOINTMENT_DEFINITION, models.AppointmentMetadata)

    async def invoke(
        self, call: Call, input: models.UpdateAppointmentInput
    ) -> MutationAttempt[models.AppointmentMetadata]:
        """Validate input and send the Freshsales write."""
        record_id = input.appointment_id
        if not _valid_contact_id(record_id) or not _valid_text(input.title):
            return self._invalid()
        return await self._update(
            call,
            f"/appointments/{record_id}",
            record_id,
            "appointment",
            {"title": input.title},
            _appointment,
            lambda updated, confirmed: confirmed.id == updated.id and confirmed.title == input.title,
            check_requested_id=True,
            not_found_kind=FailureKind.PROVIDER_REJECTION,
        )


class DeleteAppointmentOperation(_Delete[models.DeleteAppointmentInput, models.DeletedCRMRecord]):
    """Delete an appointment by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_APPOINTMENT_DEFINITION, models.DeletedCRMRecord)

    async def invoke(
        self, call: Call, input: models.DeleteAppointmentInput
    ) -> MutationAttempt[models.DeletedCRMRecord]:
        """Validate input and send the Freshsales write."""
        record_id = input.appointment_id
        if not _valid_contact_id(record_id):
            return self._invalid()
        return await self._delete(
            call,
            f"/appointments/{record_id}",
            record_id,
            lambda identity: models.DeletedCRMRecord(int(identity), True),
        )


class UpdateSalesActivityOperation(_Update[models.UpdateSalesActivityInput, models.SalesActivityMetadata]):
    """Replace a sales activity title."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_SALES_ACTIVITY_DEFINITION, models.SalesActivityMetadata)

    async def invoke(
        self, call: Call, input: models.UpdateSalesActivityInput
    ) -> MutationAttempt[models.SalesActivityMetadata]:
        """Validate input and send the Freshsales write."""
        record_id = input.sales_activity_id
        if not _valid_contact_id(record_id) or not _valid_text(input.title):
            return self._invalid()
        return await self._update(
            call,
            f"/sales_activities/{record_id}",
            record_id,
            "sales_activity",
            {"title": input.title},
            _sales_activity,
            lambda updated, confirmed: confirmed.id == updated.id and confirmed.title == input.title,
            check_requested_id=True,
            not_found_kind=FailureKind.PROVIDER_REJECTION,
        )


class DeleteSalesActivityOperation(_Delete[models.DeleteSalesActivityInput, models.DeletedCRMRecord]):
    """Delete a sales activity by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_SALES_ACTIVITY_DEFINITION, models.DeletedCRMRecord)

    async def invoke(
        self, call: Call, input: models.DeleteSalesActivityInput
    ) -> MutationAttempt[models.DeletedCRMRecord]:
        """Validate input and send the Freshsales write."""
        record_id = input.sales_activity_id
        if not _valid_contact_id(record_id):
            return self._invalid()
        return await self._delete(
            call,
            f"/sales_activities/{record_id}",
            record_id,
            lambda identity: models.DeletedCRMRecord(int(identity), True),
        )
