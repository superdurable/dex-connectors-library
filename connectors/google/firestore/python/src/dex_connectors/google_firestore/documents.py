# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Firestore document reads, writes, and bounded structured queries."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from hashlib import sha256
from typing import TypeVar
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
    WriteWindowTimeoutError,
)

from . import document_json
from ._generated import definitions
from .client import Client, Exchange
from .models import (
    CollectionsPage,
    DocumentDetailsPage,
    FirestoreDocument,
    GetDocumentInput,
    ListDocumentsInput,
    ListRootCollectionsInput,
    QueriedDocuments,
    RunDocumentQueryInput,
    WriteDocumentInput,
)
from .operations import _valid_collection_id, _valid_project_id

_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})
_OUTPUT = TypeVar("_OUTPUT")


class GetDocumentOperation:
    """Read one document in the default Firestore database."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated document read Query."""
        return definitions.GET_DOCUMENT_DEFINITION

    async def invoke(self, call: Call, input: GetDocumentInput) -> QueryAttempt[FirestoreDocument]:
        """Return the exact document and compact Firestore field JSON."""
        identity = _document_identity(input)
        if identity is None:
            return _query_defect("getDocument", FirestoreDocument(), "document identity is invalid")
        response = await self.client.get(call, identity.path)
        if response.status == 404 and not response.error:
            return QueryAttempt.branch_result(
                "notFound",
                FirestoreDocument(),
                Receipt(),
                _failure("getDocument", FailureKind.PROVIDER_REJECTION, "document does not exist"),
            )
        return _query_result(
            "getDocument",
            FirestoreDocument(),
            response,
            "found",
            lambda body: _decode_document(body, identity.name),
        )


class ListDocumentDetailsOperation:
    """Read a bounded page of documents and their fields."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated document details Query."""
        return definitions.LIST_DOCUMENT_DETAILS_DEFINITION

    async def invoke(self, call: Call, input: ListDocumentsInput) -> QueryAttempt[DocumentDetailsPage]:
        """Keep only documents from the requested collection and its next cursor."""
        operation = "listDocumentDetails"
        if (
            not _valid_project_id(input.project_id)
            or not _valid_collection_id(input.collection_id)
            or not _valid_page(input.page_size, input.page_token)
        ):
            return _query_defect(operation, DocumentDetailsPage(), "document page input is invalid")
        limit = input.page_size or 100
        params = {"pageSize": str(limit)}
        if input.page_token:
            params["pageToken"] = input.page_token
        path = _collection_path(input.project_id, input.collection_id) + "?" + urlencode(params)
        response = await self.client.get(call, path)
        return _query_result(
            operation,
            DocumentDetailsPage(),
            response,
            "listed",
            lambda body: _decode_details(body, input, limit),
        )


class RunDocumentQueryOperation:
    """Run a bounded structured query against the default database."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated structured Query."""
        return definitions.RUN_DOCUMENT_QUERY_DEFINITION

    async def invoke(self, call: Call, input: RunDocumentQueryInput) -> QueryAttempt[QueriedDocuments]:
        """Send structuredQuery JSON with an explicit limit of 1 to 100."""
        operation = "runDocumentQuery"
        empty = QueriedDocuments()
        if (
            not _valid_project_id(input.project_id)
            or not 0 < _utf8_size(input.structured_query_json) <= 65536
        ):
            return _query_defect(operation, empty, "query input is invalid")
        try:
            fields = document_json.raw_fields(input.structured_query_json)
            limit = document_json.parse(fields.get("limit", "null"))
        except (ValueError, RecursionError):
            limit = None
        if type(limit) is not int or not 1 <= limit <= 100:
            return _query_defect(operation, empty, "query limit must be 1 through 100")
        payload = document_json.encode_object({"structuredQuery": document_json.encode_object(fields)})
        response = await self.client.request(
            call, "POST", _documents_path(input.project_id) + ":runQuery", payload
        )
        return _query_result(
            operation, empty, response, "queried", lambda body: _decode_query(body, input.project_id, limit)
        )


class ListRootCollectionsOperation:
    """Read one bounded page of collection IDs in the default database."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated collection listing Query."""
        return definitions.LIST_ROOT_COLLECTIONS_DEFINITION

    async def invoke(self, call: Call, input: ListRootCollectionsInput) -> QueryAttempt[CollectionsPage]:
        """Read a page and retain its opaque continuation token."""
        operation = "listRootCollections"
        empty = CollectionsPage()
        if not _valid_project_id(input.project_id) or not _valid_page(input.page_size, input.page_token):
            return _query_defect(operation, empty, "collection listing input is invalid")
        limit = input.page_size or 100
        payload = '{"pageSize":' + str(limit)
        if input.page_token:
            payload += ',"pageToken":' + json.dumps(input.page_token, ensure_ascii=False)
        payload += "}"
        response = await self.client.request(
            call,
            "POST",
            _documents_path(input.project_id) + ":listCollectionIds",
            payload,
        )
        return _query_result(
            operation, empty, response, "listed", lambda body: _decode_collections(body, limit)
        )


class CreateDocumentOperation:
    """Create a document with a limited dispatch budget and durable read-back."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated document create Mutation."""
        return definitions.CREATE_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: WriteDocumentInput) -> IdempotencyKey:
        """Use the stable Dex call ID for every attempt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: WriteDocumentInput) -> MutationAttempt[FirestoreDocument]:
        """Fence creation and accept read-back only with the same marker and fields."""
        prepared = _write_input(input)
        if prepared is None:
            return _mutation_branch(
                "createDocument", "defect", FailureKind.VALIDATION, "document creation input is invalid"
            )
        identity, fields = prepared
        if "dexRequestId" in fields:
            return _mutation_branch(
                "createDocument", "defect", FailureKind.VALIDATION, "document contains a reserved field"
            )
        prepared_marker = sha256(str(call.id).encode()).hexdigest()[:32]
        fields["dexRequestId"] = '{"stringValue":"' + prepared_marker + '"}'
        payload = _write_payload(fields)
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _mutation_branch(
                "createDocument", "defect", FailureKind.LOCAL_DEFECT, "create dispatch fence failed"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _create_retry("document dispatch checkpoint is unreadable")
        if decision.kind in (DecisionKind.READ_BACK_REQUIRED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
            recovered, absent = await _read_back(self.client, call, identity, fields)
            if recovered is not None:
                return _created(recovered)
            if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                return _uncertain()
            if not absent:
                return _create_retry("creation could not be confirmed")
        path = (
            _collection_path(input.project_id, input.collection_id)
            + "?"
            + urlencode({"documentId": input.document_id})
        )
        try:
            response = await fence.dispatch(partial(_dispatch_create, self.client, call, path, payload))
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return _create_retry("create was not dispatched")
        except WriteWindowTimeoutError as error:
            response = Exchange(status=error.observed_status or 0, error="read")
        return await _resolve_create(
            self.client, call, identity, fields, fence, decision.prior_send_upper_bound, response
        )


class PutDocumentOperation:
    """Replace the full field map of one document or create it at that ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated document replacement Mutation."""
        return definitions.PUT_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: WriteDocumentInput) -> IdempotencyKey:
        """Use the stable call ID for retries of the absolute replacement."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: WriteDocumentInput) -> MutationAttempt[FirestoreDocument]:
        """Retry an unconfirmed provider outcome without changing the replacement."""
        operation = "putDocument"
        prepared = _write_input(input)
        if prepared is None:
            return _mutation_branch(
                operation, "defect", FailureKind.VALIDATION, "document replacement input is invalid"
            )
        identity, fields = prepared
        response = await self.client.request(call, "PATCH", identity.path, _write_payload(fields))
        failure = _safe_write_failure(operation, response)
        if failure is not None:
            return failure
        try:
            document = _decode_document(response.body.decode(), identity.name)
        except (ValueError, RecursionError):
            return _mutation_retry(operation, FailureKind.PROTOCOL, "Firestore returned an invalid document")
        return MutationAttempt.branch_result("written", document, Receipt())


class DeleteDocumentOperation:
    """Delete a document and accept a provider-confirmed already absent document."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated document deletion Mutation."""
        return definitions.DELETE_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: GetDocumentInput) -> IdempotencyKey:
        """Use the stable call ID for retries at the same document path."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: GetDocumentInput) -> MutationAttempt[FirestoreDocument]:
        """Retry ambiguous deletion responses."""
        operation = "deleteDocument"
        identity = _document_identity(input)
        if identity is None:
            return _mutation_branch(
                operation, "defect", FailureKind.VALIDATION, "document identity is invalid"
            )
        response = await self.client.request(call, "DELETE", identity.path)
        if not response.error and response.status == 204:
            return MutationAttempt.branch_result("deleted", FirestoreDocument(identity.name), Receipt())
        if not response.error and response.status == 404 and _definite_refusal(response):
            return MutationAttempt.branch_result("deleted", FirestoreDocument(identity.name), Receipt())
        failure = _safe_write_failure(operation, response)
        if failure is not None:
            return failure
        try:
            if document_json.raw_fields(response.body.decode()):
                raise ValueError("unexpected deletion body")
        except (ValueError, RecursionError):
            return _mutation_retry(
                operation, FailureKind.PROTOCOL, "Firestore returned an unconfirmed deletion response"
            )
        return MutationAttempt.branch_result("deleted", FirestoreDocument(identity.name), Receipt())


@dataclass(frozen=True, slots=True)
class _Identity:
    path: str
    name: str


@dataclass(frozen=True, slots=True)
class _FailureDecision:
    branch: str
    failure: Failure
    delay: float = 0


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "google-firestore", operation, message)


def _query_defect(operation: str, empty: _OUTPUT, message: str) -> QueryAttempt[_OUTPUT]:
    return QueryAttempt.branch_result(
        "defect", empty, Receipt(), _failure(operation, FailureKind.VALIDATION, message)
    )


def _query_result(
    operation: str,
    empty: _OUTPUT,
    response: Exchange,
    branch: str,
    parse: Callable[[str], _OUTPUT],
) -> QueryAttempt[_OUTPUT]:
    decision = _classify(operation, response)
    if decision is not None:
        if decision.branch:
            return QueryAttempt.branch_result(decision.branch, empty, Receipt(), decision.failure)
        return QueryAttempt.retry(decision.failure, decision.delay)
    try:
        value = parse(response.body.decode())
    except (ValueError, RecursionError):
        return QueryAttempt.branch_result(
            "invalidResponse",
            empty,
            Receipt(),
            _failure(operation, FailureKind.PROTOCOL, "Firestore returned invalid JSON"),
        )
    return QueryAttempt.branch_result(branch, value, Receipt())


def _classify(operation: str, response: Exchange) -> _FailureDecision | None:
    if response.error == "credential":
        if response.status:
            return _FailureDecision(
                "", _failure(operation, FailureKind.AVAILABILITY, "Firestore response cannot be confirmed")
            )
        return _FailureDecision(
            "defect",
            _failure(operation, FailureKind.AUTHENTICATION, "connection credentials are unavailable"),
        )
    if response.error == "too_large":
        return _FailureDecision(
            "invalidResponse",
            _failure(operation, FailureKind.RESPONSE_TOO_LARGE, "Firestore response exceeded the limit"),
        )
    if response.error:
        return _FailureDecision("", _failure(operation, FailureKind.TRANSPORT, "Firestore request failed"))
    if response.status == 429:
        return _FailureDecision(
            "",
            _failure(operation, FailureKind.RATE_LIMIT, "Firestore rate limited the request"),
            response.retry_after,
        )
    if response.status == 408 or response.status >= 500:
        return _FailureDecision(
            "",
            _failure(operation, FailureKind.AVAILABILITY, "Firestore is temporarily unavailable"),
            response.retry_after,
        )
    if response.status != 200:
        return _FailureDecision(
            "providerRejected",
            _failure(operation, FailureKind.PROVIDER_REJECTION, f"Firestore rejected HTTP {response.status}"),
        )
    return None


def _mutation_branch(
    operation: str, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[FirestoreDocument]:
    return MutationAttempt.branch_result(
        branch, FirestoreDocument(), Receipt(), _failure(operation, kind, message)
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[FirestoreDocument]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _safe_write_failure(operation: str, response: Exchange) -> MutationAttempt[FirestoreDocument] | None:
    if response.status != 200 and not response.error and not _definite_refusal(response):
        return _mutation_retry(
            operation,
            FailureKind.AVAILABILITY,
            "document response does not prove refusal",
            response.retry_after,
        )
    decision = _classify(operation, response)
    if decision is None:
        return None
    if decision.branch in ("", "invalidResponse"):
        return MutationAttempt.retry(decision.failure, decision.delay)
    return MutationAttempt.branch_result(decision.branch, FirestoreDocument(), Receipt(), decision.failure)


async def _dispatch_create(client: Client, call: Call, path: str, payload: str, _: datetime) -> Exchange:
    return await client.request(call, "POST", path, payload)


async def _resolve_create(
    client: Client,
    call: Call,
    identity: _Identity,
    fields: dict[str, str],
    fence: Fence,
    prior: int,
    response: Exchange,
) -> MutationAttempt[FirestoreDocument]:
    at_cap = prior + 1 >= call.max_sends
    if response.error == "credential":
        if prior or response.status:
            return (
                _uncertain()
                if at_cap
                else _create_retry("credentials became unavailable after a possible send")
            )
        return _create_retry("credential checkpoint is unavailable")
    if response.status in (429, 503):
        if not await _record_resend(fence):
            return _create_retry("create checkpoint failed")
        return _mutation_retry(
            "createDocument", FailureKind.RATE_LIMIT, "Firestore deferred creation", response.retry_after
        )
    if response.status == 409:
        recovered, _ = await _read_back(client, call, identity, fields)
        if recovered is not None:
            return _created(recovered)
        if at_cap:
            return _uncertain()
        delay = response.retry_after if _error_status(response, "ALREADY_EXISTS") else 0
        return _create_retry("creation could not be confirmed after conflict", delay)
    if response.error or response.status >= 500 or response.status == 408:
        return _uncertain() if at_cap else _create_retry("creation outcome is unknown", response.retry_after)
    if response.status != 200:
        if not _definite_refusal(response):
            return (
                _uncertain()
                if at_cap
                else _create_retry("document response does not prove refusal", response.retry_after)
            )
        if prior:
            return _uncertain()
        if not await _record_resend(fence):
            return _create_retry("refusal checkpoint is unavailable")
        return _mutation_branch(
            "createDocument",
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Firestore rejected HTTP {response.status}",
        )
    try:
        return _created(_decode_document(response.body.decode(), identity.name))
    except (ValueError, RecursionError):
        return _mutation_retry(
            "createDocument", FailureKind.PROTOCOL, "Firestore returned an invalid create response"
        )


def _create_retry(message: str, delay: float = 0) -> MutationAttempt[FirestoreDocument]:
    return _mutation_retry("createDocument", FailureKind.AVAILABILITY, message, delay)


def _uncertain() -> MutationAttempt[FirestoreDocument]:
    return MutationAttempt.uncertain(
        FirestoreDocument(),
        _failure(
            "createDocument",
            FailureKind.TRANSPORT,
            "document creation could not be confirmed after the send cap",
        ),
        Receipt(),
    )


def _created(document: FirestoreDocument) -> MutationAttempt[FirestoreDocument]:
    fields = document_json.raw_fields(document.fields_json)
    fields.pop("dexRequestId", None)
    return MutationAttempt.branch_result(
        "created", FirestoreDocument(document.name, document_json.encode_object(fields)), Receipt()
    )


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True


async def _read_back(
    client: Client,
    call: Call,
    identity: _Identity,
    expected: dict[str, str],
) -> tuple[FirestoreDocument | None, bool]:
    response = await client.get(call, identity.path)
    if response.status == 404 and not response.error:
        return None, True
    if response.status != 200 or response.error:
        return None, False
    try:
        document = _decode_document(response.body.decode(), identity.name)
        actual = document_json.parse(document.fields_json)
        wanted = document_json.parse(document_json.encode_object(expected))
        if _same_fields(actual, wanted):
            return document, False
    except (ValueError, RecursionError):
        return None, False
    return None, False


def _same_fields(actual: object, expected: object) -> bool:
    if isinstance(actual, dict) and isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            _same_fields(value, expected[key]) for key, value in actual.items()
        )
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _same_fields(left, right) for left, right in zip(actual, expected, strict=True)
        )
    if isinstance(actual, bool) or isinstance(expected, bool):
        return actual is expected
    return actual == expected


def _definite_refusal(response: Exchange) -> bool:
    return response.status in _REFUSAL_STATUSES and _error_status(response)


def _error_status(response: Exchange, expected: str = "") -> bool:
    try:
        body = document_json.parse(response.body)
    except (ValueError, RecursionError):
        return False
    if not isinstance(body, dict) or body.get("name") is not None:
        return False
    raw = body.get("error")
    return bool(
        isinstance(raw, dict)
        and type(raw.get("code")) is int
        and raw["code"] == response.status
        and isinstance(raw.get("message"), str)
        and raw["message"]
        and isinstance(raw.get("status"), str)
        and raw["status"]
        and (not expected or raw["status"] == expected)
    )


def _utf8_size(value: str) -> int:
    try:
        return len(value.encode())
    except UnicodeEncodeError:
        return -1


def _valid_page(size: int, token: str) -> bool:
    return (
        type(size) is int
        and 0 <= size <= 100
        and 0 <= _utf8_size(token) <= 4096
        and "\r" not in token
        and "\n" not in token
    )


def _valid_document_id(value: str) -> bool:
    return 0 < _utf8_size(value) <= 1500 and not re.search(r"[/\x00-\x1f\x7f]", value)


def _segment(value: str) -> str:
    return quote(value, safe=":@&=+$")


def _documents_path(project: str) -> str:
    return "/v1/projects/" + _segment(project) + "/databases/(default)/documents"


def _collection_path(project: str, collection: str) -> str:
    return _documents_path(project) + "/" + _segment(collection)


def _name_prefix(project: str) -> str:
    return f"projects/{project}/databases/(default)/documents/"


def _document_identity(input: GetDocumentInput | WriteDocumentInput) -> _Identity | None:
    if (
        not _valid_project_id(input.project_id)
        or not _valid_collection_id(input.collection_id)
        or not _valid_document_id(input.document_id)
    ):
        return None
    return _Identity(
        _collection_path(input.project_id, input.collection_id) + "/" + _segment(input.document_id),
        _name_prefix(input.project_id) + input.collection_id + "/" + input.document_id,
    )


def _write_input(input: WriteDocumentInput) -> tuple[_Identity, dict[str, str]] | None:
    identity = _document_identity(input)
    if identity is None or not 0 < _utf8_size(input.fields_json) <= 1048576:
        return None
    try:
        fields = document_json.raw_fields(input.fields_json)
    except (ValueError, RecursionError):
        return None
    if not fields or any(
        not 0 < _utf8_size(name) <= 1500 or not value.startswith("{") for name, value in fields.items()
    ):
        return None
    return identity, fields


def _write_payload(fields: dict[str, str]) -> str:
    return document_json.encode_object({"fields": document_json.encode_object(fields)})


def _string_field(fields: dict[str, str], name: str) -> str:
    value = document_json.parse(fields.get(name, "null"))
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected Firestore string field")
    return value


def _decode_document(body: str, expected_name: str = "") -> FirestoreDocument:
    raw = document_json.raw_fields(body)
    name = _string_field(raw, "name")
    fields = raw.get("fields", "")
    if not name or (expected_name and name != expected_name) or not fields.startswith("{"):
        raise ValueError("invalid document")
    return FirestoreDocument(name, document_json.compact(fields))


def _decode_details(body: str, input: ListDocumentsInput, limit: int) -> DocumentDetailsPage:
    raw = document_json.raw_fields(body)
    token = _string_field(raw, "nextPageToken")
    if not _valid_page(limit, token):
        raise ValueError("invalid token")
    prefix = _name_prefix(input.project_id) + input.collection_id + "/"
    documents: list[FirestoreDocument] = []
    for item in document_json.raw_items(raw.get("documents", "null"), limit):
        document = _decode_document(item)
        if not document.name.startswith(prefix) or not _valid_document_id(document.name[len(prefix) :]):
            raise ValueError("document is outside the named collection")
        documents.append(document)
    return DocumentDetailsPage(tuple(documents), token)


def _decode_query(body: str, project: str, limit: int) -> QueriedDocuments:
    documents: list[FirestoreDocument] = []
    for item in document_json.raw_items(body, limit):
        raw = document_json.raw_fields(item)
        if "document" not in raw:
            continue
        document = _decode_document(raw["document"])
        if not document.name.startswith(_name_prefix(project)):
            raise ValueError("document is outside the named project")
        documents.append(document)
    return QueriedDocuments(tuple(documents))


def _decode_collections(body: str, limit: int) -> CollectionsPage:
    raw = document_json.raw_fields(body)
    token = _string_field(raw, "nextPageToken")
    values = document_json.parse(raw.get("collectionIds", "null"))
    if values is None:
        values = []
    if not isinstance(values, list) or len(values) > limit or not _valid_page(limit, token):
        raise ValueError("invalid collection page")
    if any(not isinstance(value, str) or not _valid_collection_id(value) for value in values):
        raise ValueError("invalid collection ID")
    return CollectionsPage(tuple(values), token)
