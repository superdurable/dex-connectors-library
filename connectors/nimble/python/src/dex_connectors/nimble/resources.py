# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Nimble contact and note operations with Go-compatible provider decisions."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import quote, urlencode

import httpx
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
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    parse_retry_after,
    read_bounded_body,
    send_traced,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import (
    CREATE_CONTACT_DEFINITION,
    CREATE_CONTACT_NOTE_DEFINITION,
    DELETE_CONTACT_DEFINITION,
    DELETE_CONTACT_NOTE_DEFINITION,
    GET_CONTACT_NOTE_DEFINITION,
    LIST_CONTACT_NOTES_DEFINITION,
    SEARCH_CONTACT_IDS_DEFINITION,
    UPDATE_CONTACT_DEFINITION,
    UPDATE_CONTACT_NOTE_DEFINITION,
)
from .client import (
    Client,
    _contact_ids_page,
    _CredentialError,
    _failure,
    _first_field_value,
    _invalid,
    _Outcome,
    _page_parts,
    _valid_contact_id,
)
from .models import (
    ContactIDsPage,
    ContactMetadata,
    ContactNote,
    ContactNotesPage,
    CreateContactInput,
    CreateContactNoteInput,
    DeleteContactInput,
    DeleteContactNoteInput,
    DeletedContact,
    DeletedContactNote,
    GetContactNoteInput,
    ListContactNotesInput,
    SearchContactIDsInput,
    UpdateContactInput,
    UpdateContactNoteInput,
)


class SearchContactIDsOperation:
    """Search one page of Nimble contact IDs."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return SEARCH_CONTACT_IDS_DEFINITION

    async def invoke(self, call: Call, input: SearchContactIDsInput) -> QueryAttempt[ContactIDsPage]:
        """Search one page of Nimble contact IDs."""
        return await _search_contact_ids(self._client, call, input)


class CreateContactOperation:
    """Create a person contact in Nimble."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CREATE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateContactInput) -> MutationAttempt[ContactMetadata]:
        """Create a person contact in Nimble."""
        return await _create_contact(self._client, call, input)


class UpdateContactOperation:
    """Replace the fields of a Nimble contact."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return UPDATE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateContactInput) -> MutationAttempt[ContactMetadata]:
        """Replace the fields of a Nimble contact."""
        return await _update_contact(self._client, call, input)


class DeleteContactOperation:
    """Delete a contact without the force option."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return DELETE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteContactInput) -> MutationAttempt[DeletedContact]:
        """Delete a contact without the force option."""
        return await _delete_contact(self._client, call, input)


class ListContactNotesOperation:
    """List one page of notes attached to a contact."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LIST_CONTACT_NOTES_DEFINITION

    async def invoke(self, call: Call, input: ListContactNotesInput) -> QueryAttempt[ContactNotesPage]:
        """List one page of notes attached to a contact."""
        return await _list_contact_notes(self._client, call, input)


class GetContactNoteOperation:
    """Read one Nimble contact note."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return GET_CONTACT_NOTE_DEFINITION

    async def invoke(self, call: Call, input: GetContactNoteInput) -> QueryAttempt[ContactNote]:
        """Read one Nimble contact note."""
        return await _get_contact_note(self._client, call, input)


class CreateContactNoteOperation:
    """Write a note attached to one or more contacts."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CREATE_CONTACT_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateContactNoteInput) -> MutationAttempt[ContactNote]:
        """Write a note attached to one or more contacts."""
        return await _create_contact_note(self._client, call, input)


class UpdateContactNoteOperation:
    """Replace a Nimble contact note and its associations."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return UPDATE_CONTACT_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateContactNoteInput) -> MutationAttempt[ContactNote]:
        """Replace a Nimble contact note and its associations."""
        return await _update_contact_note(self._client, call, input)


class DeleteContactNoteOperation:
    """Delete a Nimble contact note."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return DELETE_CONTACT_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteContactNoteInput) -> MutationAttempt[DeletedContactNote]:
        """Delete a Nimble contact note."""
        return await _delete_contact_note(self._client, call, input)


Output = TypeVar("Output")
Created = TypeVar("Created", ContactMetadata, ContactNote)
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


async def _search_contact_ids(
    client: Client,
    call: Call,
    input: SearchContactIDsInput,
) -> QueryAttempt[ContactIDsPage]:
    operation = "searchContactIDs"
    if not input.keyword.strip() or not _valid_page(input.page, input.per_page):
        return _query_defect(operation, ContactIDsPage())
    query = urlencode({"keyword": input.keyword, "page": input.page, "per_page": input.per_page})
    return await _query(
        client,
        call,
        operation,
        "/contacts/ids?" + query,
        "listed",
        ContactIDsPage(),
        _contact_ids_page,
    )


async def _list_contact_notes(
    client: Client,
    call: Call,
    input: ListContactNotesInput,
) -> QueryAttempt[ContactNotesPage]:
    operation = "listContactNotes"
    if not _valid_contact_id(input.contact_id) or not _valid_page(input.page, input.per_page):
        return _query_defect(operation, ContactNotesPage())
    query = urlencode({"page": input.page, "per_page": input.per_page})
    return await _query(
        client,
        call,
        operation,
        f"/contacts/{input.contact_id}/notes?{query}",
        "listed",
        ContactNotesPage(),
        _notes_page,
        has_not_found=True,
    )


async def _get_contact_note(
    client: Client,
    call: Call,
    input: GetContactNoteInput,
) -> QueryAttempt[ContactNote]:
    operation = "getContactNote"
    if not _valid_contact_id(input.note_id):
        return _query_defect(operation, ContactNote())
    return await _query(
        client,
        call,
        operation,
        f"/contacts/notes/{input.note_id}",
        "found",
        ContactNote(),
        _decode_note,
        has_not_found=True,
    )


async def _query(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    branch: str,
    empty: Output,
    decode: Callable[[Any], Output],
    *,
    has_not_found: bool = False,
) -> QueryAttempt[Output]:
    response = await client.get(call, operation, path, has_not_found)
    if isinstance(response, _Outcome):
        return response.with_empty(empty)
    try:
        return QueryAttempt.branch_result(branch, decode(response), Receipt())
    except ValueError:
        return _invalid(operation, empty)


def _valid_page(page: int, per_page: int) -> bool:
    return type(page) is int and page >= 1 and type(per_page) is int and 1 <= per_page <= 100


def _query_defect(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _failure(
        operation,
        "defect",
        FailureKind.VALIDATION,
        "the Nimble query input is invalid",
    ).with_empty(empty)


async def _create_contact(
    client: Client,
    call: Call,
    input: CreateContactInput,
) -> MutationAttempt[ContactMetadata]:
    operation = "createContact"
    if not (input.first_name.strip() or input.last_name.strip()):
        return _mutation_defect(operation, ContactMetadata())
    fields = {
        name: [{"value": value}]
        for name, value in (
            ("first name", input.first_name),
            ("last name", input.last_name),
            ("email", input.email_address),
        )
        if value
    }
    return await _create(
        client,
        call,
        CREATE_CONTACT_DEFINITION,
        "/contact",
        200,
        {"fields": fields, "record_type": "person"},
        ContactMetadata(),
        _decode_written_contact,
        _read_created_contact,
    )


async def _create_contact_note(
    client: Client,
    call: Call,
    input: CreateContactNoteInput,
) -> MutationAttempt[ContactNote]:
    operation = "createContactNote"
    payload = _note_payload(input)
    if payload is None:
        return _mutation_defect(operation, ContactNote())
    return await _create(
        client,
        call,
        CREATE_CONTACT_NOTE_DEFINITION,
        "/contacts/notes",
        201,
        payload,
        ContactNote(),
        _decode_note,
        _read_created_note,
    )


async def _update_contact(
    client: Client,
    call: Call,
    input: UpdateContactInput,
) -> MutationAttempt[ContactMetadata]:
    operation = "updateContact"
    if not _valid_contact_id(input.contact_id) or not input.fields:
        return _mutation_defect(operation, ContactMetadata())
    if any(not name.strip() or not values for name, values in input.fields.items()):
        return _mutation_defect(operation, ContactMetadata())
    fields = {
        name: [
            {"value": entry.value, **({"modifier": entry.modifier} if entry.modifier else {})}
            for entry in entries
        ]
        for name, entries in input.fields.items()
    }
    return await _repeatable_write(
        client,
        call,
        operation,
        "PUT",
        f"/contact/{input.contact_id}?type=1",
        {"fields": fields},
        ContactMetadata(),
        "updated",
        lambda body: _decode_written_contact(_json(body)),
    )


async def _update_contact_note(
    client: Client,
    call: Call,
    input: UpdateContactNoteInput,
) -> MutationAttempt[ContactNote]:
    operation = "updateContactNote"
    payload = _note_payload(input)
    if not _valid_contact_id(input.note_id) or payload is None:
        return _mutation_defect(operation, ContactNote())
    return await _repeatable_write(
        client,
        call,
        operation,
        "PUT",
        f"/contacts/notes/{input.note_id}",
        payload,
        ContactNote(),
        "updated",
        lambda body: _decode_note(_json(body)),
    )


async def _delete_contact(
    client: Client,
    call: Call,
    input: DeleteContactInput,
) -> MutationAttempt[DeletedContact]:
    operation = "deleteContact"
    if not _valid_contact_id(input.contact_id):
        return _mutation_defect(operation, DeletedContact())

    def decode(body: bytes) -> DeletedContact:
        if body:
            raise ValueError("Nimble returned a contradictory deletion receipt")
        return DeletedContact(input.contact_id)

    return await _repeatable_write(
        client,
        call,
        operation,
        "DELETE",
        f"/contact/{input.contact_id}",
        None,
        DeletedContact(),
        "deleted",
        decode,
    )


async def _delete_contact_note(
    client: Client,
    call: Call,
    input: DeleteContactNoteInput,
) -> MutationAttempt[DeletedContactNote]:
    operation = "deleteContactNote"
    if not _valid_contact_id(input.note_id):
        return _mutation_defect(operation, DeletedContactNote())

    def decode(body: bytes) -> DeletedContactNote:
        document = _document(_json(body))
        if (
            document.get("id") != input.note_id
            or document.get("error") is not None
            or (document.get("success") is not None and document["success"] is not True)
        ):
            raise ValueError("Nimble returned a contradictory note deletion receipt")
        return DeletedContactNote(input.note_id)

    return await _repeatable_write(
        client,
        call,
        operation,
        "DELETE",
        f"/contacts/notes/{input.note_id}",
        None,
        DeletedContactNote(),
        "deleted",
        decode,
    )


def _note_payload(input: CreateContactNoteInput | UpdateContactNoteInput) -> dict[str, Any] | None:
    if (
        not 1 <= len(input.contact_ids) <= 10
        or not all(_valid_contact_id(id) for id in input.contact_ids)
        or not input.note.strip()
        or not input.note_preview.strip()
    ):
        return None
    return {"contact_ids": list(input.contact_ids), "note": input.note, "note_preview": input.note_preview}


@dataclass(frozen=True, slots=True)
class _WriteResponse:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    transport_failed: bool = False
    credentials_failed: bool = False


async def _send_write(
    client: Client,
    call: Call,
    method: str,
    path: str,
    payload: dict[str, Any] | None = None,
    deadline: datetime | None = None,
) -> _WriteResponse:
    try:
        request = await client.build_request(call, method, path, payload)
        if deadline is not None:
            remaining = max(0, (deadline - datetime.now(UTC)).total_seconds())
            timeouts = request.extensions.get("timeout", {})
            request.extensions["timeout"] = {
                phase: min(timeouts.get(phase) or remaining, remaining)
                for phase in ("connect", "read", "write", "pool")
            }
        response, _ = await send_traced(client.http_client, request)
    except _CredentialError:
        return _WriteResponse(credentials_failed=True)
    except (ProviderTransportError, httpx.HTTPError, ValueError):
        return _WriteResponse(transport_failed=True)
    try:
        delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
        try:
            body = await read_bounded_body(response, client.max_response_bytes)
        except (ProviderTransportError, BodyTooLargeError):
            return _WriteResponse(response.status_code, retry_after=delay, transport_failed=True)
        return _WriteResponse(response.status_code, body, delay)
    finally:
        await response.aclose()


async def _repeatable_write(
    client: Client,
    call: Call,
    operation: str,
    method: str,
    path: str,
    payload: dict[str, Any] | None,
    empty: Output,
    branch: str,
    decode: Callable[[bytes], Output],
) -> MutationAttempt[Output]:
    response = await _send_write(client, call, method, path, payload)
    if response.credentials_failed:
        return _mutation_defect(operation, empty, FailureKind.AUTHENTICATION)
    if response.transport_failed:
        return _retry(operation, FailureKind.TRANSPORT, "Nimble request failed")
    status = response.status
    if status in (408, 429) or status >= 500:
        return _retry(
            operation, FailureKind.AVAILABILITY, "Nimble is temporarily unavailable", response.retry_after
        )
    if status != 200:
        if not _definite_refusal(response):
            return _retry(operation, FailureKind.TRANSPORT, "Nimble outcome is unknown", response.retry_after)
        if status == 404:
            return _mutation_branch(operation, "notFound", empty, FailureKind.NOT_FOUND, "resource not found")
        return _mutation_branch(
            operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION, "Nimble refused the request"
        )
    try:
        return MutationAttempt.branch_result(branch, decode(response.body), Receipt())
    except ValueError:
        return _retry(operation, FailureKind.PROTOCOL, "Nimble returned an invalid receipt")


async def _create(
    client: Client,
    call: Call,
    definition: MutationDefinition,
    path: str,
    accepted_status: int,
    payload: dict[str, Any],
    empty: Created,
    decode: Callable[[Any], Created],
    decode_read_back: Callable[[Any, str], Created],
) -> MutationAttempt[Created]:
    operation = definition.operation.operation_id
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_defect(operation, empty, FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(operation, FailureKind.AVAILABILITY, "dispatch checkpoint is unreadable")
    if decision.marker and decision.marker.provider_id:
        return await _read_back(
            client,
            call,
            operation,
            path,
            empty,
            decode_read_back,
            decision.marker.provider_id,
        )
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(
            empty, _cause(operation, FailureKind.TRANSPORT, "an earlier create may have succeeded"), Receipt()
        )
    prior_sends = decision.prior_send_upper_bound

    async def send(deadline: datetime) -> _WriteResponse:
        return await _send_write(client, call, "POST", path, payload, deadline)

    try:
        response = await fence.dispatch(send)
    except (CheckpointError, InsufficientAttemptTimeError):
        return _retry(operation, FailureKind.AVAILABILITY, "Nimble create was not dispatched")
    except (TimeoutError, DispatchNotAllowedError):
        response = _WriteResponse(transport_failed=True)

    return await _classify_create(
        operation,
        fence,
        response,
        accepted_status,
        empty,
        decode,
        prior_sends=prior_sends,
        can_resend=prior_sends + 1 < call.max_sends,
    )


async def _classify_create(
    operation: str,
    fence: Fence,
    response: _WriteResponse,
    accepted_status: int,
    empty: Created,
    decode: Callable[[Any], Created],
    *,
    prior_sends: int,
    can_resend: bool,
) -> MutationAttempt[Created]:
    if response.credentials_failed:
        if prior_sends:
            return _retry(operation, FailureKind.AUTHENTICATION, "credentials are unavailable for recovery")
        try:
            await fence.record_not_sent()
        except (CheckpointError, DispatchNotAllowedError):
            return _retry(operation, FailureKind.AVAILABILITY, "no-send checkpoint failed")
        return _mutation_defect(operation, empty, FailureKind.AUTHENTICATION)
    if response.status in (429, 503):
        if not await _record_can_resend(fence):
            return _retry(operation, FailureKind.AVAILABILITY, "retry checkpoint failed")
        kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
        return _retry(operation, kind, "Nimble temporarily rejected the create", response.retry_after)
    if response.transport_failed or response.status >= 500:
        return _unconfirmed(operation, empty, FailureKind.AVAILABILITY, can_resend, response.retry_after)
    if response.status != accepted_status:
        is_refusal = _definite_refusal(response)
        if prior_sends or not is_refusal:
            delay = 0 if is_refusal else response.retry_after
            return _unconfirmed(operation, empty, FailureKind.TRANSPORT, can_resend, delay)
        if not await _record_can_resend(fence):
            return _retry(operation, FailureKind.AVAILABILITY, "refusal checkpoint failed")
        return _mutation_branch(
            operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION, "Nimble refused the create"
        )
    try:
        document = _json(response.body)
    except ValueError:
        kind = FailureKind.AVAILABILITY if operation == "createContact" else FailureKind.PROTOCOL
        delay = response.retry_after if operation == "createContact" else 0
        return _unconfirmed(operation, empty, kind, can_resend, delay)
    try:
        value = decode(document)
    except ValueError:
        return _unconfirmed(operation, empty, FailureKind.PROTOCOL, can_resend)
    try:
        await fence.record_provider_id(value.id)
    except CheckpointError:
        # The provider confirmed acceptance.
        pass
    return MutationAttempt.branch_result("created", value, Receipt(provider_object_id=value.id))


async def _read_back(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    empty: Created,
    decode: Callable[[Any, str], Created],
    provider_id: str,
) -> MutationAttempt[Created]:
    response = await _send_write(client, call, "GET", path + "/" + quote(provider_id, safe=""))
    if (
        response.credentials_failed
        or response.transport_failed
        or response.status == 429
        or response.status >= 500
    ):
        return _retry(
            operation, FailureKind.AVAILABILITY, "Nimble read-back is unavailable", response.retry_after
        )
    if response.status == 200:
        try:
            value = decode(_json(response.body), provider_id)
            return MutationAttempt.branch_result("created", value, Receipt(provider_object_id=value.id))
        except ValueError:
            pass
    return MutationAttempt.uncertain(
        empty,
        _cause(operation, FailureKind.TRANSPORT, "created resource could not be confirmed by ID"),
        Receipt(provider_object_id=provider_id),
    )


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _definite_refusal(response: _WriteResponse) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    try:
        envelope = _document(_json(response.body))
    except ValueError:
        return False
    for key in ("id", "resource", "contact", "note", "data", "success"):
        if envelope.get(key) is not None and envelope[key] is not False:
            return False
    error = envelope.get("error")
    if _has_text(error) or (isinstance(error, dict) and _has_text(error.get("message"))):
        return True
    errors = envelope.get("errors")
    return (
        isinstance(errors, list)
        and all(
            item is None
            or isinstance(item, dict)
            and (item.get("message") is None or isinstance(item["message"], str))
            for item in errors
        )
        and any(isinstance(item, dict) and _has_text(item.get("message")) for item in errors)
    )


def _has_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _notes_page(document: Any) -> ContactNotesPage:
    resources, metadata = _page_parts(document)
    return ContactNotesPage(tuple(_decode_note(item, checks_error=False) for item in resources), *metadata)


def _decode_note(value: Any, *, checks_error: bool = True) -> ContactNote:
    document = _document(value)
    if (checks_error and document.get("error") is not None) or not _valid_contact_id(document.get("id")):
        raise ValueError("Nimble note ID missing")
    return ContactNote(document["id"], _text(document.get("note")), _text(document.get("note_preview")))


def _decode_written_contact(value: Any) -> ContactMetadata:
    document = _document(value)
    if document.get("error") is not None or not _valid_contact_id(document.get("id")):
        raise ValueError("Nimble contact ID missing")
    return _contact_metadata(document, has_modifier=True)


def _read_created_contact(value: Any, provider_id: str) -> ContactMetadata:
    resources = _document(value).get("resources")
    if not isinstance(resources, list) or len(resources) != 1:
        raise ValueError("Nimble read-back contact missing")
    contact = _document(resources[0])
    contact_id = contact.get("id")
    if (
        not isinstance(contact_id, str)
        or not _valid_contact_id(contact_id)
        or contact_id.lower() != provider_id.lower()
    ):
        raise ValueError("Nimble read-back contact does not match")
    return _contact_metadata(contact, has_modifier=False)


def _read_created_note(value: Any, provider_id: str) -> ContactNote:
    note = _decode_note(value)
    if note.id != provider_id:
        raise ValueError("Nimble read-back note does not match")
    return note


def _contact_metadata(document: dict[str, Any], *, has_modifier: bool) -> ContactMetadata:
    fields = _document(document["fields"]) if document.get("fields") is not None else {}
    for values in fields.values():
        if values is None:
            continue
        if not isinstance(values, list):
            raise ValueError("Nimble returned an invalid contact field list")
        for value in values:
            field = _document(value) if value is not None else {}
            _text(field.get("value"))
            if has_modifier:
                _text(field.get("modifier"))
    return ContactMetadata(
        document["id"],
        _first_field_value(fields.get("first name")),
        _first_field_value(fields.get("last name")),
        _first_field_value(fields.get("email")),
    )


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    raise ValueError("Nimble returned a non-text field")


def _reject_constant(value: str) -> Any:
    raise ValueError("invalid Nimble JSON constant")


def _json(body: bytes) -> Any:
    return json.loads(body, parse_constant=_reject_constant)


def _document(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    raise ValueError("Nimble returned a non-object response")


def _cause(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "nimble", operation, message)


def _mutation_defect(
    operation: str,
    empty: Output,
    kind: FailureKind = FailureKind.VALIDATION,
) -> MutationAttempt[Output]:
    return _mutation_branch(operation, "defect", empty, kind, "Nimble operation is not configured correctly")


def _mutation_branch(
    operation: str,
    branch: str,
    empty: Output,
    kind: FailureKind,
    message: str,
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _cause(operation, kind, message))


def _retry(
    operation: str,
    kind: FailureKind,
    message: str,
    delay: float = 0,
) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_cause(operation, kind, message), delay)


def _unconfirmed(
    operation: str,
    empty: Output,
    kind: FailureKind,
    can_resend: bool,
    delay: float = 0,
) -> MutationAttempt[Output]:
    cause = _cause(operation, kind, "Nimble create outcome is unknown")
    if can_resend:
        return MutationAttempt.retry(cause, delay)
    return MutationAttempt.uncertain(empty, cause, Receipt())
