# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Productboard feature and note operations with Go-compatible provider decisions."""

import json
import re
from collections.abc import Callable
from datetime import datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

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
    ARCHIVE_NOTE_DEFINITION,
    CREATE_FEATURE_DEFINITION,
    CREATE_TEXT_NOTE_DEFINITION,
    DELETE_FEATURE_DEFINITION,
    DELETE_NOTE_DEFINITION,
    GET_FEATURE_DEFINITION,
    GET_NOTE_DEFINITION,
    LIST_NOTES_DEFINITION,
    RENAME_FEATURE_DEFINITION,
    RENAME_NOTE_DEFINITION,
)
from .client import Client, _Exchange, _next_cursor, _valid_cursor
from .models import (
    ArchivedNote,
    ArchiveNoteInput,
    CreateFeatureInput,
    CreateTextNoteInput,
    DeletedFeature,
    DeletedNote,
    DeleteFeatureInput,
    DeleteNoteInput,
    FeatureMetadata,
    GetFeatureInput,
    GetNoteInput,
    ListNotesInput,
    NoteMetadata,
    NotesPage,
    RenamedNote,
    RenameFeatureInput,
    RenameNoteInput,
)


class GetFeatureOperation:
    """Read one Productboard feature by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return GET_FEATURE_DEFINITION

    async def invoke(self, call: Call, input: GetFeatureInput) -> QueryAttempt[FeatureMetadata]:
        """Read one Productboard feature by ID."""
        return await _get_feature(self._client, call, input)


class CreateFeatureOperation:
    """Create a feature below a Productboard component."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CREATE_FEATURE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateFeatureInput) -> MutationAttempt[FeatureMetadata]:
        """Create a feature below a Productboard component."""
        return await _create_feature(self._client, call, input)


class RenameFeatureOperation:
    """Replace the name of a Productboard feature."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return RENAME_FEATURE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: RenameFeatureInput) -> MutationAttempt[FeatureMetadata]:
        """Replace the name of a Productboard feature."""
        return await _rename_feature(self._client, call, input)


class DeleteFeatureOperation:
    """Delete one Productboard feature and its subfeatures."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return DELETE_FEATURE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteFeatureInput) -> MutationAttempt[DeletedFeature]:
        """Delete one Productboard feature and its subfeatures."""
        return await _delete_feature(self._client, call, input)


class ListNotesOperation:
    """List one page of Productboard note metadata."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LIST_NOTES_DEFINITION

    async def invoke(self, call: Call, input: ListNotesInput) -> QueryAttempt[NotesPage]:
        """List one page of Productboard note metadata."""
        return await _list_notes(self._client, call, input)


class GetNoteOperation:
    """Read one note without returning its content."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return GET_NOTE_DEFINITION

    async def invoke(self, call: Call, input: GetNoteInput) -> QueryAttempt[NoteMetadata]:
        """Read one note without returning its content."""
        return await _get_note(self._client, call, input)


class CreateTextNoteOperation:
    """Create a Productboard text note."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CREATE_TEXT_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateTextNoteInput) -> MutationAttempt[NoteMetadata]:
        """Create a Productboard text note."""
        return await _create_text_note(self._client, call, input)


class RenameNoteOperation:
    """Replace the title of a Productboard note."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return RENAME_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: RenameNoteInput) -> MutationAttempt[RenamedNote]:
        """Replace the title of a Productboard note."""
        return await _rename_note(self._client, call, input)


class ArchiveNoteOperation:
    """Archive a Productboard note."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return ARCHIVE_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: ArchiveNoteInput) -> MutationAttempt[ArchivedNote]:
        """Archive a Productboard note."""
        return await _archive_note(self._client, call, input)


class DeleteNoteOperation:
    """Delete one Productboard note and its relationships."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return DELETE_NOTE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteNoteInput) -> MutationAttempt[DeletedNote]:
        """Delete one Productboard note and its relationships."""
        return await _delete_note(self._client, call, input)


Output = TypeVar("Output")
Created = TypeVar("Created", FeatureMetadata, NoteMetadata)
_UUID = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
_NOTE_TYPES = {"textNote", "conversationNote", "opportunityNote"}
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


async def _get_feature(client: Client, call: Call, input: GetFeatureInput) -> QueryAttempt[FeatureMetadata]:
    operation = "getFeature"
    if not _valid_id(input.feature_id):
        return _query_branch(operation, "defect", FeatureMetadata(), FailureKind.VALIDATION)
    response = await client._exchange(call, "GET", _feature_lookup(input.feature_id))
    return _read(
        operation,
        response,
        "found",
        FeatureMetadata(),
        lambda body: _read_feature(body, input.feature_id),
        has_not_found=True,
    )


async def _get_note(client: Client, call: Call, input: GetNoteInput) -> QueryAttempt[NoteMetadata]:
    operation = "getNote"
    if not _valid_id(input.note_id):
        return _query_branch(operation, "defect", NoteMetadata(), FailureKind.VALIDATION)
    response = await client._exchange(call, "GET", _note_lookup(input.note_id))
    return _read(
        operation,
        response,
        "found",
        NoteMetadata(),
        lambda body: _read_note(body, input.note_id),
        has_not_found=True,
    )


async def _list_notes(client: Client, call: Call, input: ListNotesInput) -> QueryAttempt[NotesPage]:
    operation = "listNotes"
    if not _valid_cursor(input.page_cursor):
        return _query_branch(operation, "defect", NotesPage(), FailureKind.VALIDATION)
    query = {"fields[]": "name"}
    if input.page_cursor:
        query["pageCursor"] = input.page_cursor
    response = await client._exchange(call, "GET", "/notes?" + urlencode(query))

    def decode(body: bytes) -> NotesPage:
        document = _document(_json(body))
        entries = document.get("data")
        if not isinstance(entries, list):
            raise ValueError("Productboard note list is incomplete")
        return NotesPage(
            tuple(_decode_note(value) for value in entries), _next_cursor(document, client.base_url, "notes")
        )

    return _read(operation, response, "listed", NotesPage(), decode)


def _read(
    operation: str,
    response: _Exchange,
    branch: str,
    empty: Output,
    decode: Callable[[bytes], Output],
    *,
    has_not_found: bool = False,
) -> QueryAttempt[Output]:
    if response.error == "credential":
        return _query_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if response.status == 404 and has_not_found:
        return _query_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
    kind = _retry_kind(response)
    if kind:
        return QueryAttempt.retry(_cause(operation, kind), response.retry_after)
    if response.status != 200:
        return _query_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if not response.error:
        try:
            return QueryAttempt.branch_result(branch, decode(response.body), Receipt())
        except ValueError:
            pass
    return _query_branch(operation, "invalidResponse", empty, FailureKind.PROTOCOL)


async def _rename_feature(
    client: Client,
    call: Call,
    input: RenameFeatureInput,
) -> MutationAttempt[FeatureMetadata]:
    operation = "renameFeature"
    empty = FeatureMetadata()
    if not _valid_id(input.feature_id) or not _valid_name(input.name):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    response = await client._exchange(
        call, "PATCH", "/entities/" + input.feature_id, _fields(name=input.name)
    )
    return _repeatable(
        operation,
        response,
        "renamed",
        empty,
        FeatureMetadata(input.feature_id, input.name),
        expected_type="feature",
    )


async def _rename_note(client: Client, call: Call, input: RenameNoteInput) -> MutationAttempt[RenamedNote]:
    operation = "renameNote"
    empty = RenamedNote()
    if not _valid_id(input.note_id) or not _valid_name(input.name):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    response = await client._exchange(call, "PATCH", "/notes/" + input.note_id, _fields(name=input.name))
    return _repeatable(operation, response, "renamed", empty, RenamedNote(input.note_id, input.name))


async def _archive_note(client: Client, call: Call, input: ArchiveNoteInput) -> MutationAttempt[ArchivedNote]:
    operation = "archiveNote"
    empty = ArchivedNote()
    if not _valid_id(input.note_id):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    response = await client._exchange(call, "PATCH", "/notes/" + input.note_id, _fields(archived=True))
    return _repeatable(operation, response, "archived", empty, ArchivedNote(input.note_id))


async def _delete_feature(
    client: Client,
    call: Call,
    input: DeleteFeatureInput,
) -> MutationAttempt[DeletedFeature]:
    return await _delete(
        client,
        call,
        "deleteFeature",
        "/entities/",
        DeletedFeature(),
        DeletedFeature(input.feature_id),
    )


async def _delete_note(client: Client, call: Call, input: DeleteNoteInput) -> MutationAttempt[DeletedNote]:
    return await _delete(client, call, "deleteNote", "/notes/", DeletedNote(), DeletedNote(input.note_id))


Identified = TypeVar("Identified", FeatureMetadata, RenamedNote, ArchivedNote, DeletedFeature, DeletedNote)
Deleted = TypeVar("Deleted", DeletedFeature, DeletedNote)


async def _delete(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    empty: Deleted,
    output: Deleted,
) -> MutationAttempt[Deleted]:
    if not _valid_id(output.id):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    response = await client._exchange(call, "DELETE", path + output.id)
    return _repeatable(operation, response, "deleted", empty, output, success_status=204)


def _repeatable(
    operation: str,
    response: _Exchange,
    branch: str,
    empty: Identified,
    output: Identified,
    *,
    success_status: int = 200,
    expected_type: str = "",
) -> MutationAttempt[Identified]:
    if response.error == "credential":
        return _mutation_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if response.status == 404 and _definite_refusal(response):
        return _mutation_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
    kind = _retry_kind(response)
    if kind:
        return _retry(operation, kind, response.retry_after)
    if response.status != success_status:
        if _definite_refusal(response):
            return _mutation_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        return _retry(operation, FailureKind.TRANSPORT)
    if success_status == 200:
        if response.error or _created_id(response.body, expected_type) != output.id:
            return _retry(operation, FailureKind.PROTOCOL)
    elif response.error:
        return _retry(operation, FailureKind.TRANSPORT)
    return MutationAttempt.branch_result(branch, output, Receipt())


async def _create_feature(
    client: Client,
    call: Call,
    input: CreateFeatureInput,
) -> MutationAttempt[FeatureMetadata]:
    if not _valid_id(input.parent_component_id) or not _valid_name(input.name):
        return _mutation_branch("createFeature", "defect", FeatureMetadata(), FailureKind.VALIDATION)
    payload = {
        "data": {
            "type": "feature",
            "fields": {"name": input.name},
            "relationships": [
                {"type": "parent", "target": {"type": "component", "id": input.parent_component_id}}
            ],
        }
    }
    return await _create(
        client,
        call,
        CREATE_FEATURE_DEFINITION,
        "/entities",
        payload,
        FeatureMetadata(),
        input.name,
        lambda id: FeatureMetadata(id, input.name),
        _feature_lookup,
        _read_feature,
        expected_type="feature",
    )


async def _create_text_note(
    client: Client,
    call: Call,
    input: CreateTextNoteInput,
) -> MutationAttempt[NoteMetadata]:
    if not _valid_name(input.name) or not _valid_content(input.content):
        return _mutation_branch("createTextNote", "defect", NoteMetadata(), FailureKind.VALIDATION)
    payload = {"data": {"type": "textNote", "fields": {"name": input.name, "content": input.content}}}
    return await _create(
        client,
        call,
        CREATE_TEXT_NOTE_DEFINITION,
        "/notes",
        payload,
        NoteMetadata(),
        input.name,
        lambda id: NoteMetadata(id, "textNote", input.name),
        _note_lookup,
        _read_note,
    )


async def _create(
    client: Client,
    call: Call,
    definition: MutationDefinition,
    path: str,
    payload: dict[str, Any],
    empty: Created,
    name: str,
    make_output: Callable[[str], Created],
    lookup: Callable[[str], str],
    decode: Callable[[bytes, str], Created],
    *,
    expected_type: str = "",
) -> MutationAttempt[Created]:
    operation = definition.operation.operation_id
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_branch(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(operation, FailureKind.AVAILABILITY)
    prior_sends = decision.prior_send_upper_bound
    provider_id = decision.marker.provider_id if decision.marker else ""
    if provider_id:
        response = await client._exchange(call, "GET", lookup(provider_id))
        if response.status == 200 and not response.error:
            try:
                output = decode(response.body, provider_id)
                if output.name == name:
                    return MutationAttempt.branch_result("created", output, Receipt())
            except ValueError:
                pass
        if prior_sends >= call.max_sends:
            return _uncertain(operation, empty)
        return _retry(operation, FailureKind.AVAILABILITY)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _uncertain(operation, empty)
    at_cap = prior_sends + 1 >= call.max_sends
    request = await client._prepare(call, "POST", path, payload)
    if isinstance(request, _Exchange):
        if request.error == "credential" and prior_sends:
            return _unknown(operation, empty, at_cap)
        kind = FailureKind.AUTHENTICATION if request.error == "credential" else FailureKind.LOCAL_DEFECT
        return _mutation_branch(operation, "defect", empty, kind)

    async def send(deadline: datetime) -> _Exchange:
        return await client._dispatch(request, deadline)

    try:
        response = await fence.dispatch(send)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
        return _retry(operation, FailureKind.TRANSPORT)
    return await _classify_create(
        operation,
        fence,
        response,
        empty,
        make_output,
        prior_sends,
        at_cap,
        expected_type,
    )


async def _classify_create(
    operation: str,
    fence: Fence,
    response: _Exchange,
    empty: Created,
    make_output: Callable[[str], Created],
    prior_sends: int,
    at_cap: bool,
    expected_type: str,
) -> MutationAttempt[Created]:
    if response.error == "request":
        if response.is_not_sent:
            await _record_can_resend(fence)
        return _retry(operation, FailureKind.TRANSPORT)
    if response.status in (429, 503):
        if not await _record_can_resend(fence):
            return _retry(operation, FailureKind.AVAILABILITY)
        return _retry(operation, _retry_kind(response) or FailureKind.AVAILABILITY, response.retry_after)
    if response.status != 201:
        if response.error or not _definite_refusal(response):
            return _unknown(operation, empty, at_cap)
        if not await _record_can_resend(fence):
            return _retry(operation, FailureKind.AVAILABILITY)
        if prior_sends:
            return _unknown(operation, empty, at_cap)
        return _mutation_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    id = _created_id(response.body, expected_type) if not response.error else ""
    if not id:
        return _unknown(operation, empty, at_cap)
    try:
        await fence.record_provider_id(id)
    except CheckpointError:
        return _retry(operation, FailureKind.AVAILABILITY)
    return MutationAttempt.branch_result("created", make_output(id), Receipt())


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
        return True
    except (CheckpointError, DispatchNotAllowedError):
        return False


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    try:
        message = _document(_json(response.body)).get("message")
        return isinstance(message, str) and bool(message)
    except ValueError:
        return False


def _read_feature(body: bytes, id: str) -> FeatureMetadata:
    entity = _document(_document(_json(body)).get("data"))
    name = _document(entity.get("fields")).get("name")
    if entity.get("id") != id or entity.get("type") != "feature" or not isinstance(name, str) or not name:
        raise ValueError("Productboard feature identity or name is incomplete")
    return FeatureMetadata(id, name)


def _read_note(body: bytes, id: str) -> NoteMetadata:
    note = _decode_note(_document(_json(body)).get("data"))
    if note.id != id:
        raise ValueError("Productboard returned an unexpected note ID")
    return note


def _decode_note(value: Any) -> NoteMetadata:
    note = _document(value)
    id, kind = note.get("id"), note.get("type")
    name = _document(note.get("fields")).get("name")
    if not isinstance(id, str) or not _valid_id(id) or not isinstance(kind, str) or kind not in _NOTE_TYPES:
        raise ValueError("Productboard note identity or type is invalid")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Productboard note title is missing")
    return NoteMetadata(id, kind, name)


def _created_id(body: bytes, expected_type: str) -> str:
    try:
        entity = _document(_document(_json(body)).get("data"))
        id = entity.get("id")
        if (
            isinstance(id, str)
            and _valid_id(id)
            and (not expected_type or entity.get("type") == expected_type)
        ):
            return id
    except ValueError:
        pass
    return ""


def _feature_lookup(id: str) -> str:
    return f"/entities/{id}?fields%5B%5D=name"


def _note_lookup(id: str) -> str:
    return f"/notes/{id}?fields=name"


def _fields(**values: str | bool) -> dict[str, Any]:
    return {"data": {"fields": values}}


def _valid_id(value: object) -> bool:
    return isinstance(value, str) and _UUID.fullmatch(value) is not None


def _valid_name(value: str) -> bool:
    return _valid_cursor(value) and bool(value.strip()) and len(value.encode()) <= 500


def _valid_content(value: str) -> bool:
    try:
        return 1 <= len(value.encode("utf-8")) <= 100_000
    except UnicodeEncodeError:
        return False


def _document(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    raise ValueError("Productboard response is not an object")


def _reject_non_json_number(value: str) -> Any:
    raise ValueError("Productboard response contains a non-JSON number")


def _json(body: bytes) -> Any:
    return json.loads(body, parse_constant=_reject_non_json_number)


def _retry_kind(response: _Exchange) -> FailureKind | None:
    if response.status == 429:
        return FailureKind.RATE_LIMIT
    if response.status == 408 or response.status >= 500:
        return FailureKind.AVAILABILITY
    if response.error and response.status == 0:
        return FailureKind.TRANSPORT
    return None


def _cause(operation: str, kind: FailureKind) -> Failure:
    return Failure(
        kind, "productboard", operation, f"Productboard {operation}: {kind.value.lower().replace('_', ' ')}"
    )


def _query_branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _cause(operation, kind))


def _mutation_branch(
    operation: str, branch: str, empty: Output, kind: FailureKind
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _cause(operation, kind))


def _retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_cause(operation, kind), delay)


def _uncertain(operation: str, empty: Output) -> MutationAttempt[Output]:
    return MutationAttempt.uncertain(empty, _cause(operation, FailureKind.TRANSPORT), Receipt())


def _unknown(operation: str, empty: Output, at_cap: bool) -> MutationAttempt[Output]:
    return _uncertain(operation, empty) if at_cap else _retry(operation, FailureKind.TRANSPORT)
