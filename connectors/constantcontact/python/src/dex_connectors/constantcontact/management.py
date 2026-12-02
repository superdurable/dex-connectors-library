# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Constant Contact contacts, lists, segments, and activities."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime
from ipaddress import ip_address
from typing import TYPE_CHECKING, Generic, TypeVar, cast
from urllib.parse import parse_qs, urlencode, urlsplit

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
from ._wire import _CONTACT_ID, _decode_contact, _Exchange, _parse_json

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


@dataclass(frozen=True)
class _Outcome:
    branch: str
    kind: FailureKind
    message: str
    delay: float = 0

    def failure(self, operation: str) -> Failure:
        return Failure(self.kind, "constantcontact", operation, self.message)


class _Operation(Generic[_Input, _Output]):
    operation: str

    def __init__(self, client: Client) -> None:
        self.client = client


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return self.contract

    async def read(
        self, call: Call, path: str, branch: str, empty: _Output, decode: Callable[[object], _Output]
    ) -> QueryAttempt[_Output]:
        exchange = await self.client._request(call, "GET", path)
        outcome = _response_failure(self.operation, exchange, allow_not_found=branch == "found")
        if outcome is None:
            if exchange.status != 200:
                outcome = _rejected(exchange.status, branch == "found")
            else:
                try:
                    return QueryAttempt.branch_result(branch, decode(_parse_json(exchange.body)), Receipt())
                except ValueError:
                    outcome = _Outcome(
                        "invalidResponse", FailureKind.PROTOCOL, "Constant Contact response is invalid"
                    )
        if not outcome.branch:
            return QueryAttempt.retry(outcome.failure(self.operation), outcome.delay)
        return QueryAttempt.branch_result(outcome.branch, empty, Receipt(), outcome.failure(self.operation))


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation definition."""
        return self.contract

    def idempotency_key(self, call_id: CallID, _input: _Input) -> IdempotencyKey:
        """Correlate every attempt with its original call."""
        return IdempotencyKey(call_id)

    def failure(self, empty: _Output, outcome: _Outcome) -> MutationAttempt[_Output]:
        failure = outcome.failure(self.operation)
        if not outcome.branch:
            return MutationAttempt.retry(failure, outcome.delay)
        if outcome.branch == "uncertain":
            return MutationAttempt.uncertain(empty, failure, Receipt())
        return MutationAttempt.branch_result(outcome.branch, empty, Receipt(), failure)

    def defect(self, empty: _Output, message: str) -> MutationAttempt[_Output]:
        return self.failure(empty, _Outcome("defect", FailureKind.VALIDATION, message))

    def rejected(self, empty: _Output, status: int) -> MutationAttempt[_Output]:
        return self.failure(empty, _rejected(status, True))

    async def write(
        self,
        call: Call,
        method: str,
        path: str,
        branch: str,
        empty: _Output,
        decode: Callable[[object], _Output],
        statuses: tuple[int, ...],
        payload: object = None,
        *,
        protocol_delay: bool = False,
    ) -> MutationAttempt[_Output]:
        exchange = await self.client._request(call, method, path, payload)
        outcome = _response_failure(self.operation, exchange, allow_not_found=True, write=True)
        if outcome is None:
            if exchange.status not in statuses:
                outcome = _Outcome(
                    "",
                    FailureKind.AVAILABILITY,
                    "Constant Contact write outcome is unknown",
                    exchange.retry_after,
                )
            else:
                try:
                    raw = None if exchange.status == 204 else _parse_json(exchange.body)
                    return MutationAttempt.branch_result(branch, decode(raw), Receipt())
                except ValueError:
                    delay = exchange.retry_after if protocol_delay else 0
                    outcome = _Outcome(
                        "", FailureKind.PROTOCOL, "Constant Contact write response is invalid", delay
                    )
        return self.failure(empty, outcome)

    async def create(
        self,
        call: Call,
        path: str,
        payload: object,
        empty: _Output,
        decode: Callable[[object], _Output],
        input: _Input,
        read_back: Callable[[Client, Call, _Input], Awaitable[_Output | None]],
        identify: Callable[[_Output], str],
        subject: str,
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self.failure(
                empty, _Outcome("defect", FailureKind.LOCAL_DEFECT, "dispatch fence unavailable")
            )
        decision = await fence.decide()
        checkpoint = _Outcome("", FailureKind.AVAILABILITY, "dispatch checkpoint unavailable")
        uncertain = _Outcome(
            "uncertain", FailureKind.TRANSPORT, f"previous {subject} creation cannot be confirmed"
        )
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self.failure(empty, checkpoint)
        prior_sends = decision.prior_send_upper_bound
        if prior_sends or decision.kind != DecisionKind.SEND_ALLOWED:
            try:
                recovered = await read_back(self.client, call, input)
            except ValueError:
                return self.failure(
                    empty, _Outcome("", FailureKind.AVAILABILITY, f"{subject} read-back unavailable")
                )
            if (
                recovered is not None
                and decision.marker is not None
                and identify(recovered) == decision.marker.provider_id
            ):
                return MutationAttempt.branch_result("created", recovered, Receipt())
            if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                return self.failure(empty, uncertain)
        token, credential_exchange = await self.client._resolve_token(call)
        if credential_exchange.error:
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                if subject == "segment":
                    return self.failure(empty, checkpoint)
            if credential_exchange.error == "credential" and not prior_sends:
                return self.failure(
                    empty,
                    _Outcome(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Constant Contact credentials are unavailable or invalid",
                    ),
                )
            return self.failure(
                empty,
                _Outcome("", FailureKind.AVAILABILITY, "Constant Contact credentials could not be refreshed"),
            )

        async def dispatch(_: datetime) -> _Exchange:
            return await self.client._request(call, "POST", path, payload, token=token)

        try:
            exchange = await fence.dispatch(dispatch)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return self.failure(empty, checkpoint)
        except TimeoutError:
            exchange = _Exchange(error="request")

        if exchange.status in (429, 503):
            if not await _record_refusal(fence):
                return self.failure(empty, checkpoint)
            kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
            return self.failure(
                empty,
                _Outcome("", kind, f"Constant Contact did not create the {subject}", exchange.retry_after),
            )
        if exchange.error or exchange.status == 408 or exchange.status >= 500:
            return self.failure(
                empty, _Outcome("", FailureKind.TRANSPORT, f"{subject} creation outcome is unknown")
            )
        if exchange.status >= 400:
            if prior_sends or not _definite_refusal(exchange):
                if prior_sends + 1 >= call.max_sends:
                    return self.failure(empty, uncertain)
                return self.failure(
                    empty, _Outcome("", FailureKind.AVAILABILITY, f"{subject} creation outcome is unknown")
                )
            if not await _record_refusal(fence):
                return self.failure(empty, checkpoint)
            return self.failure(
                empty,
                _Outcome(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    f"Constant Contact rejected HTTP {exchange.status}",
                ),
            )
        try:
            if exchange.status not in (200, 201):
                raise ValueError("unexpected creation status")
            output = decode(_parse_json(exchange.body))
        except ValueError:
            return self.failure(
                empty, _Outcome("", FailureKind.PROTOCOL, f"{subject} creation response is invalid")
            )
        try:
            await fence.record_provider_id(identify(output))
        except (CheckpointError, DispatchNotAllowedError):
            if subject == "segment":
                return self.failure(empty, checkpoint)
        return MutationAttempt.branch_result("created", output, Receipt())


class GetSegmentOperation(_Query[models.GetSegmentInput, models.SegmentMetadata]):
    """Read a segment and its complete selection criteria."""

    contract = contracts.GET_SEGMENT_DEFINITION
    operation = "getSegment"

    async def invoke(self, call: Call, input: models.GetSegmentInput) -> QueryAttempt[models.SegmentMetadata]:
        """Read a segment and its complete selection criteria."""
        empty = models.SegmentMetadata()
        if not _positive_int64(input.segment_id):
            return _query_defect(self, empty, "segment ID must be positive")
        return await self.read(call, f"/segments/{input.segment_id}", "found", empty, _full_segment)


class ListSegmentsOperation(_Query[models.ListSegmentsInput, models.SegmentsPage]):
    """Read a bounded page of segments."""

    contract = contracts.LIST_SEGMENTS_DEFINITION
    operation = "listSegments"

    async def invoke(self, call: Call, input: models.ListSegmentsInput) -> QueryAttempt[models.SegmentsPage]:
        """Read a bounded page of segments."""
        empty = models.SegmentsPage()
        if (
            not 0 <= input.limit <= 1000
            or input.sort_by not in ("", "date", "name")
            or not _bounded(input.cursor, 4096)
        ):
            return _query_defect(self, empty, "invalid segment page options")
        path = _path("/segments", limit=input.limit, sort_by=input.sort_by, next=input.cursor)
        return await self.read(call, path, "listed", empty, _segments_page)


class CreateSegmentOperation(_Mutation[models.CreateSegmentInput, models.SegmentMetadata]):
    """Create a uniquely named segment with complete selection criteria."""

    contract = contracts.CREATE_SEGMENT_DEFINITION
    operation = "createSegment"

    async def invoke(
        self, call: Call, input: models.CreateSegmentInput
    ) -> MutationAttempt[models.SegmentMetadata]:
        """Create a uniquely named segment with complete selection criteria."""
        empty = models.SegmentMetadata()
        if not _valid_segment(input.name, input.segment_criteria):
            return self.defect(empty, "invalid segment settings")
        return await self.create(
            call,
            "/segments",
            _segment_payload(input),
            empty,
            _full_segment,
            input,
            _find_segment,
            lambda segment: str(segment.segment_id),
            "segment",
        )


class UpdateSegmentOperation(_Mutation[models.UpdateSegmentInput, models.SegmentMetadata]):
    """Replace one segment's name and complete criteria."""

    contract = contracts.UPDATE_SEGMENT_DEFINITION
    operation = "updateSegment"

    async def invoke(
        self, call: Call, input: models.UpdateSegmentInput
    ) -> MutationAttempt[models.SegmentMetadata]:
        """Replace one segment's name and complete criteria."""
        empty = models.SegmentMetadata()
        if not _positive_int64(input.segment_id) or not _valid_segment(input.name, input.segment_criteria):
            return self.defect(empty, "invalid segment settings")
        return await self.write(
            call,
            "PUT",
            f"/segments/{input.segment_id}",
            "updated",
            empty,
            _full_segment,
            (200,),
            _segment_payload(input),
            protocol_delay=True,
        )


class DeleteSegmentOperation(_Mutation[models.DeleteSegmentInput, models.DeleteSegmentOutput]):
    """Remove one segment from the active collection."""

    contract = contracts.DELETE_SEGMENT_DEFINITION
    operation = "deleteSegment"

    async def invoke(
        self, call: Call, input: models.DeleteSegmentInput
    ) -> MutationAttempt[models.DeleteSegmentOutput]:
        """Remove one segment from the active collection."""
        empty = models.DeleteSegmentOutput()
        if not _positive_int64(input.segment_id):
            return self.defect(empty, "segment ID must be positive")
        return await self.write(
            call,
            "DELETE",
            f"/segments/{input.segment_id}",
            "deleted",
            empty,
            lambda _: models.DeleteSegmentOutput(input.segment_id),
            (204,),
        )


class GetActivityOperation(_Query[models.GetActivityInput, models.ActivityMetadata]):
    """Read the current state and progress of one recent bulk activity."""

    contract = contracts.GET_ACTIVITY_DEFINITION
    operation = "getActivity"

    async def invoke(
        self, call: Call, input: models.GetActivityInput
    ) -> QueryAttempt[models.ActivityMetadata]:
        """Read the current state and progress of one recent bulk activity."""
        empty = models.ActivityMetadata()
        if not _CONTACT_ID.fullmatch(input.activity_id):
            return _query_defect(self, empty, "activity ID must be a UUID")
        return await self.read(call, f"/activities/{input.activity_id}", "found", empty, _activity)


class ListActivitiesOperation(_Query[models.ListActivitiesInput, models.ActivitiesPage]):
    """Read recent bulk activity states retained for ten days."""

    contract = contracts.LIST_ACTIVITIES_DEFINITION
    operation = "listActivities"

    async def invoke(
        self, call: Call, input: models.ListActivitiesInput
    ) -> QueryAttempt[models.ActivitiesPage]:
        """Read recent bulk activity states retained for ten days."""
        empty = models.ActivitiesPage()
        if not 0 <= input.max_items <= 1000:
            return _query_defect(self, empty, "maxItems must be 1 through 1000")

        def decode(raw: object) -> models.ActivitiesPage:
            activities = tuple(_activity(item) for item in _collection(raw, "activities"))
            return models.ActivitiesPage(activities[: input.max_items or None])

        return await self.read(call, "/activities", "listed", empty, decode)


class CreateContactOperation(_Mutation[models.CreateContactInput, models.ContactMetadata]):
    """Create an email contact with its documented permission and source."""

    contract = contracts.CREATE_CONTACT_DEFINITION
    operation = "createContact"

    async def invoke(
        self, call: Call, input: models.CreateContactInput
    ) -> MutationAttempt[models.ContactMetadata]:
        """Create an email contact with its documented permission and source."""
        empty = models.ContactMetadata()
        if (
            not _email(input.email_address)
            or not _bounded(input.first_name, 50)
            or not _bounded(input.last_name, 50)
            or input.email_permission not in ("explicit", "implicit", "not_set")
            or input.create_source not in ("Account", "Contact")
        ):
            return self.defect(empty, "invalid contact email, name, permission, or source")
        payload: dict[str, object] = {
            "email_address": {"address": input.email_address, "permission_to_send": input.email_permission},
            "create_source": input.create_source,
        }
        if input.first_name:
            payload["first_name"] = input.first_name
        if input.last_name:
            payload["last_name"] = input.last_name
        return await self.create(
            call,
            "/contacts",
            payload,
            empty,
            _decode_contact,
            input,
            _find_contact,
            lambda contact: contact.contact_id,
            "contact",
        )


class ListContactsOperation(_Query[models.ListContactsInput, models.ContactsPage]):
    """Search contacts by exact email or page through the contact collection."""

    contract = contracts.LIST_CONTACTS_DEFINITION
    operation = "listContacts"

    async def invoke(self, call: Call, input: models.ListContactsInput) -> QueryAttempt[models.ContactsPage]:
        """Search contacts by exact email or page through the contact collection."""
        empty = models.ContactsPage()
        if (
            not 0 <= input.limit <= 500
            or not _bounded(input.cursor, 4096)
            or not _bounded(input.email_address, 254)
        ):
            return _query_defect(self, empty, "invalid contact search input")
        path = _path("/contacts", cursor=input.cursor, email=input.email_address, limit=input.limit)
        return await self.read(call, path, "listed", empty, _contacts_page)


class UpdateContactOperation(_Mutation[models.UpdateContactInput, models.ContactMetadata]):
    """Update selected contact name and company fields while preserving other core fields."""

    contract = contracts.UPDATE_CONTACT_DEFINITION
    operation = "updateContact"

    async def invoke(
        self, call: Call, input: models.UpdateContactInput
    ) -> MutationAttempt[models.ContactMetadata]:
        """Update selected contact name and company fields while preserving other core fields."""
        empty = models.ContactMetadata()
        fields = {
            "first_name": input.first_name,
            "last_name": input.last_name,
            "job_title": input.job_title,
            "company_name": input.company_name,
        }
        if (
            not _CONTACT_ID.fullmatch(input.contact_id)
            or input.update_source not in ("Account", "Contact")
            or all(value is None for value in fields.values())
            or any(value is not None and not _bounded(value, 50) for value in fields.values())
        ):
            return self.defect(empty, "invalid contact ID, source, or changed fields")
        path = f"/contacts/{input.contact_id}"
        exchange = await self.client._request(call, "GET", path)
        failure = _response_failure(self.operation, exchange, allow_not_found=True)
        if failure is not None:
            return self.failure(empty, failure)
        if exchange.status != 200:
            return self.rejected(empty, exchange.status)
        try:
            payload = _contact_update(_parse_json(exchange.body), input, fields)
        except ValueError:
            return self.failure(
                empty, _Outcome("invalidResponse", FailureKind.PROTOCOL, "invalid contact core fields")
            )

        def decode(raw: object) -> models.ContactMetadata:
            contact = _decode_contact(raw)
            if contact.contact_id != input.contact_id:
                raise ValueError("updated contact ID differs")
            return contact

        return await self.write(call, "PUT", path, "updated", empty, decode, (200,), payload)


class DeleteContactOperation(_Mutation[models.DeleteContactInput, models.DeleteContactOutput]):
    """Delete one contact and its list memberships by contact UUID."""

    contract = contracts.DELETE_CONTACT_DEFINITION
    operation = "deleteContact"

    async def invoke(
        self, call: Call, input: models.DeleteContactInput
    ) -> MutationAttempt[models.DeleteContactOutput]:
        """Delete one contact and its list memberships by contact UUID."""
        empty = models.DeleteContactOutput()
        if not _CONTACT_ID.fullmatch(input.contact_id):
            return self.defect(empty, "contact ID must be a UUID")
        return await self.write(
            call,
            "DELETE",
            f"/contacts/{input.contact_id}",
            "deleted",
            empty,
            lambda _: models.DeleteContactOutput(input.contact_id),
            (204,),
        )


class GetContactListOperation(_Query[models.GetContactListInput, models.ContactListMetadata]):
    """Read one contact list by UUID."""

    contract = contracts.GET_CONTACT_LIST_DEFINITION
    operation = "getContactList"

    async def invoke(
        self, call: Call, input: models.GetContactListInput
    ) -> QueryAttempt[models.ContactListMetadata]:
        """Read one contact list by UUID."""
        empty = models.ContactListMetadata()
        if not _CONTACT_ID.fullmatch(input.list_id):
            return _query_defect(self, empty, "list ID must be a UUID")
        return await self.read(call, f"/contact_lists/{input.list_id}", "found", empty, _contact_list)


class ListContactListsOperation(_Query[models.ListContactListsInput, models.ContactListsPage]):
    """Read a bounded collection of contact lists, optionally by exact name."""

    contract = contracts.LIST_CONTACT_LISTS_DEFINITION
    operation = "listContactLists"

    async def invoke(
        self, call: Call, input: models.ListContactListsInput
    ) -> QueryAttempt[models.ContactListsPage]:
        """Read a bounded collection of contact lists, optionally by exact name."""
        empty = models.ContactListsPage()
        if not 0 <= input.limit <= 1000 or not _bounded(input.name, 255):
            return _query_defect(self, empty, "invalid list page input")
        return await self.read(
            call,
            _path("/contact_lists", limit=input.limit, name=input.name),
            "listed",
            empty,
            lambda raw: models.ContactListsPage(
                tuple(_contact_list(item) for item in _collection(raw, "lists"))
            ),
        )


class CreateContactListOperation(_Mutation[models.CreateContactListInput, models.ContactListMetadata]):
    """Create one named contact list."""

    contract = contracts.CREATE_CONTACT_LIST_DEFINITION
    operation = "createContactList"

    async def invoke(
        self, call: Call, input: models.CreateContactListInput
    ) -> MutationAttempt[models.ContactListMetadata]:
        """Create one named contact list."""
        empty = models.ContactListMetadata()
        if not _valid_list(input.name, input.description):
            return self.defect(empty, "invalid list name or description")
        return await self.create(
            call,
            "/contact_lists",
            _list_payload(input),
            empty,
            _contact_list,
            input,
            _find_list,
            lambda contact_list: contact_list.list_id,
            "list",
        )


class UpdateContactListOperation(_Mutation[models.UpdateContactListInput, models.ContactListMetadata]):
    """Replace the name, description, and favorite state of one list."""

    contract = contracts.UPDATE_CONTACT_LIST_DEFINITION
    operation = "updateContactList"

    async def invoke(
        self, call: Call, input: models.UpdateContactListInput
    ) -> MutationAttempt[models.ContactListMetadata]:
        """Replace the name, description, and favorite state of one list."""
        empty = models.ContactListMetadata()
        if not _CONTACT_ID.fullmatch(input.list_id) or not _valid_list(input.name, input.description):
            return self.defect(empty, "invalid list ID, name, or description")
        return await self.write(
            call,
            "PUT",
            f"/contact_lists/{input.list_id}",
            "updated",
            empty,
            _contact_list,
            (200,),
            _list_payload(input),
        )


class DeleteContactListOperation(_Mutation[models.DeleteContactListInput, models.DeleteContactListOutput]):
    """Request asynchronous deletion of one contact list."""

    contract = contracts.DELETE_CONTACT_LIST_DEFINITION
    operation = "deleteContactList"

    async def invoke(
        self, call: Call, input: models.DeleteContactListInput
    ) -> MutationAttempt[models.DeleteContactListOutput]:
        """Request asynchronous deletion of one contact list."""
        empty = models.DeleteContactListOutput()
        if not _CONTACT_ID.fullmatch(input.list_id):
            return self.defect(empty, "list ID must be a UUID")

        def decode(raw: object) -> models.DeleteContactListOutput:
            return models.DeleteContactListOutput(input.list_id, _uuid(_object(raw), "activity_id"))

        return await self.write(
            call, "DELETE", f"/contact_lists/{input.list_id}", "accepted", empty, decode, (200, 202)
        )


def _query_defect(operation: _Query[_Input, _Output], empty: _Output, message: str) -> QueryAttempt[_Output]:
    error = Failure(FailureKind.VALIDATION, "constantcontact", operation.operation, message)
    return QueryAttempt.branch_result("defect", empty, Receipt(), error)


async def _record_refusal(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _rejected(status: int, allow_not_found: bool) -> _Outcome:
    kind = FailureKind.NOT_FOUND if status == 404 else FailureKind.PROVIDER_REJECTION
    branch = "notFound" if status == 404 and allow_not_found else "providerRejected"
    return _Outcome(branch, kind, f"Constant Contact rejected HTTP {status}")


def _response_failure(
    operation: str,
    exchange: _Exchange,
    *,
    allow_not_found: bool,
    write: bool = False,
) -> _Outcome | None:
    status, error, delay = exchange.status, exchange.error, exchange.retry_after
    if error == "credential":
        return _Outcome(
            "defect", FailureKind.AUTHENTICATION, "Constant Contact credentials are unavailable or invalid"
        )
    if error == "refresh":
        return _Outcome("", FailureKind.AVAILABILITY, "Constant Contact credentials could not be refreshed")
    if error == "request":
        return _Outcome("", FailureKind.TRANSPORT, "Constant Contact request failed")
    if status == 429:
        return _Outcome("", FailureKind.RATE_LIMIT, "Constant Contact rate limited the request", delay)
    if status == 408 or status >= 500 or (operation == "listContacts" and status == 202):
        return _Outcome("", FailureKind.AVAILABILITY, "Constant Contact is temporarily unavailable", delay)
    if operation == "deleteContact":
        if status == 204:
            return None
        if _definite_refusal(exchange):
            return _rejected(status, True)
        return _Outcome("", FailureKind.AVAILABILITY, "contact deletion outcome is unknown", delay)
    if operation == "listContacts" and status != 200:
        return _Outcome(
            "providerRejected", FailureKind.PROVIDER_REJECTION, f"Constant Contact rejected HTTP {status}"
        )
    if write and (error == "too_large" or (status >= 400 and not error and not _definite_refusal(exchange))):
        return _Outcome("", FailureKind.AVAILABILITY, "Constant Contact write outcome is unknown", delay)
    if error == "too_large":
        return _Outcome(
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "Constant Contact response exceeded the configured limit",
        )
    if error:
        return _Outcome(
            "",
            FailureKind.TRANSPORT,
            "Constant Contact response was interrupted",
            0 if operation == "listContacts" else delay,
        )
    return _rejected(status, allow_not_found) if status >= 400 else None


def _definite_refusal(exchange: _Exchange) -> bool:
    if exchange.error or exchange.status not in _REFUSAL_STATUSES:
        return False
    try:
        response = _object(_parse_json(exchange.body))
    except ValueError:
        return False
    fields = [(key.lower(), value) for key, value in response.items()]
    if any(key.endswith("id") or key in {"contacts", "lists", "segments"} for key, _ in fields):
        return False
    return any(key.startswith("error") and value not in (None, "", [], {}) for key, value in fields)


def _path(base: str, **parameters: str | int) -> str:
    encoded = urlencode(sorted((key, value) for key, value in parameters.items() if value))
    return f"{base}?{encoded}" if encoded else base


def _bounded(value: str, limit: int) -> bool:
    return len(value.encode()) <= limit and "\r" not in value and "\n" not in value


def _email(value: str) -> bool:
    try:
        if len(value.encode()) > 80:
            return False
    except UnicodeEncodeError:
        return False
    local, separator, domain = value.partition("@")
    if not separator or not _email_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]"):
        literal = domain[1:-1]
        if "%" in literal:
            return False
        try:
            ip_address(literal)
        except ValueError:
            return False
        return True
    return _email_atom(domain)


def _email_atom(value: str) -> bool:
    excluded = '()<>[]:;@\\,"'
    return (
        bool(value)
        and not value.startswith(".")
        and not value.endswith(".")
        and ".." not in value
        and all(
            ord(character) >= 128 or ("!" <= character <= "~" and character not in excluded)
            for character in value
        )
    )


def _positive_int64(value: int) -> bool:
    return type(value) is int and 0 < value <= (1 << 63) - 1


def _valid_list(name: str, description: str) -> bool:
    return bool(name.strip()) and len(name.encode()) <= 255 and len(description.encode()) <= 255


def _valid_segment(name: str, criteria: str) -> bool:
    if not name.strip() or len(name.encode()) > 255 or len(criteria.encode()) > 16384:
        return False
    try:
        return bool(_object(_parse_json(criteria)))
    except ValueError:
        return False


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("expected provider object")
    return cast(dict[str, object], value)


def _text(wire: dict[str, object], key: str) -> str:
    value = wire.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"expected text field {key}")
    return value


def _integer(wire: dict[str, object], key: str) -> int:
    value = wire.get(key)
    if value is None:
        return 0
    if not isinstance(value, int) or isinstance(value, bool) or not -(1 << 63) <= value < (1 << 63):
        raise ValueError(f"expected integer field {key}")
    return value


def _uuid(wire: dict[str, object], key: str) -> str:
    value = _text(wire, key)
    if not _CONTACT_ID.fullmatch(value):
        raise ValueError(f"expected UUID field {key}")
    return value


def _collection(raw: object, key: str) -> list[object]:
    items = _object(raw).get(key)
    if not isinstance(items, list):
        raise ValueError(f"expected collection {key}")
    return cast(list[object], items)


def _cursor(raw: object, key: str) -> str:
    links = _object(raw).get("_links")
    if links is None:
        return ""
    link = _object(links).get("next")
    href = _text(_object(link), "href") if link is not None else ""
    if not href:
        return ""
    parsed = urlsplit(href)
    values = parse_qs(parsed.query, keep_blank_values=True).get(key, [])
    if not values or not values[0]:
        raise ValueError("provider page cursor missing")
    if key == "cursor" and (parsed.netloc or not parsed.path.endswith("/contacts")):
        raise ValueError("invalid contacts page link")
    if key == "next" and (parsed.scheme or not _bounded(values[0], 4096)):
        raise ValueError("invalid segments page link")
    return values[0]


def _segment(raw: object) -> models.SegmentMetadata:
    wire = _object(raw)
    segment_id, name = _integer(wire, "segment_id"), _text(wire, "name")
    if not _positive_int64(segment_id) or not name.strip():
        raise ValueError("invalid segment")
    return models.SegmentMetadata(segment_id, name, _text(wire, "segment_criteria"))


def _full_segment(raw: object) -> models.SegmentMetadata:
    segment = _segment(raw)
    if not _valid_segment(segment.name, segment.segment_criteria):
        raise ValueError("invalid segment criteria")
    return segment


def _segments_page(raw: object) -> models.SegmentsPage:
    return models.SegmentsPage(
        tuple(_segment(item) for item in _collection(raw, "segments")), _cursor(raw, "next")
    )


def _contacts_page(raw: object) -> models.ContactsPage:
    return models.ContactsPage(
        tuple(_decode_contact(item) for item in _collection(raw, "contacts")), _cursor(raw, "cursor")
    )


def _contact_list(raw: object) -> models.ContactListMetadata:
    wire = _object(raw)
    name, favorite = _text(wire, "name"), wire.get("favorite")
    if not name.strip() or (favorite is not None and not isinstance(favorite, bool)):
        raise ValueError("invalid contact list")
    return models.ContactListMetadata(
        _uuid(wire, "list_id"), name, _text(wire, "description"), bool(favorite)
    )


def _activity(raw: object) -> models.ActivityMetadata:
    wire = _object(raw)
    state, percent = _text(wire, "state"), _integer(wire, "percent_done")
    value = wire.get("status")
    status = {} if value is None else _object(value)
    total, completed = _integer(status, "items_total_count"), _integer(status, "items_completed_count")
    if not state.strip() or not 0 <= percent <= 100 or total < 0 or completed < 0:
        raise ValueError("invalid activity")
    return models.ActivityMetadata(_uuid(wire, "activity_id"), state, percent, total, completed)


def _contact_update(
    raw: object,
    input: models.UpdateContactInput,
    fields: dict[str, str | None],
) -> dict[str, object]:
    wire = _object(raw)
    if _text(wire, "contact_id") != input.contact_id:
        raise ValueError("contact ID differs")
    payload: dict[str, object] = {"update_source": input.update_source}
    for key, value in fields.items():
        current = _text(wire, key)
        payload[key] = current if value is None else value
    email = wire.get("email_address")
    if email is not None:
        channel = _object(email)
        address, permission = _text(channel, "address"), _text(channel, "permission_to_send")
        if not address or not permission:
            raise ValueError("invalid email channel")
        payload["email_address"] = {"address": address, "permission_to_send": permission}
    for key in ("birthday_month", "birthday_day"):
        if wire.get(key) is not None:
            payload[key] = _integer(wire, key)
    anniversary = _text(wire, "anniversary")
    if anniversary:
        payload["anniversary"] = anniversary
    return payload


def _segment_payload(input: models.CreateSegmentInput | models.UpdateSegmentInput) -> dict[str, object]:
    return {"name": input.name, "segment_criteria": input.segment_criteria}


def _list_payload(input: models.CreateContactListInput | models.UpdateContactListInput) -> dict[str, object]:
    return {"name": input.name, "description": input.description, "favorite": input.favorite}


async def _read_back(client: Client, call: Call, path: str) -> object:
    exchange = await client._request(call, "GET", path)
    if exchange.error or exchange.status == 429 or exchange.status >= 500:
        raise ValueError("provider read-back unavailable")
    return _parse_json(exchange.body) if exchange.status == 200 else None


async def _find_contact(
    client: Client, call: Call, input: models.CreateContactInput
) -> models.ContactMetadata | None:
    raw = await _read_back(client, call, _path("/contacts", email=input.email_address))
    if raw is not None:
        for item in _collection(raw, "contacts"):
            contact = _decode_contact(item)
            if (
                contact.email_address.casefold() == input.email_address.casefold()
                and contact.first_name == input.first_name
                and contact.last_name == input.last_name
                and contact.email_permission == input.email_permission
            ):
                return contact
    return None


async def _find_list(
    client: Client, call: Call, input: models.CreateContactListInput
) -> models.ContactListMetadata | None:
    raw = await _read_back(client, call, _path("/contact_lists", name=input.name))
    if raw is not None:
        for item in _collection(raw, "lists"):
            contact_list = _contact_list(item)
            if (contact_list.name, contact_list.description, contact_list.favorite) == (
                input.name,
                input.description,
                input.favorite,
            ):
                return contact_list
    return None


async def _find_segment(
    client: Client, call: Call, input: models.CreateSegmentInput
) -> models.SegmentMetadata | None:
    raw = await _read_back(client, call, "/segments?limit=1000")
    if raw is not None:
        for item in _segments_page(raw).segments:
            if item.name != input.name:
                continue
            detail = _full_segment(await _read_back(client, call, f"/segments/{item.segment_id}"))
            return detail if detail.segment_criteria == input.segment_criteria else None
    return None
