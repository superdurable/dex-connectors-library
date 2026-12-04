# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Elasticsearch index management, document retrieval, and bounded document creation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Any, TypeVar
from urllib.parse import quote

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
from dex_connectors.sdk.singledispatch import DecisionKind, Fence, WriteWindowTimeoutError

from . import _wire

if TYPE_CHECKING:
    from .client import Client, Exchange
from ._generated import definitions
from .models import (
    CreateDocumentInput,
    GetDocumentInput,
    IndexDetails,
    IndexedDocument,
    IndexList,
    IndexNameInput,
    IndexResult,
    ListIndicesInput,
    RetrievedDocument,
    UpdateDocumentInput,
)

_Output = TypeVar("_Output")


@dataclass(frozen=True, slots=True)
class _Issue:
    kind: FailureKind
    message: str
    branch: str = ""
    delay: float = 0

    def failure(self, operation: str) -> Failure:
        return Failure(self.kind, "elasticsearch", operation, self.message)

    def query(self, operation: str, empty: _Output) -> QueryAttempt[_Output]:
        failure = self.failure(operation)
        if self.branch:
            return QueryAttempt.branch_result(self.branch, empty, Receipt(), failure)
        return QueryAttempt.retry(failure, self.delay)

    def mutation(self, operation: str, empty: _Output) -> MutationAttempt[_Output]:
        failure = self.failure(operation)
        if self.branch:
            return MutationAttempt.branch_result(self.branch, empty, Receipt(), failure)
        return MutationAttempt.retry(failure, self.delay)


def _exchange_issue(exchange: Exchange, *, read: bool = False, document_read: bool = False) -> _Issue | None:
    if exchange.error == "credentials":
        return _Issue(FailureKind.AUTHENTICATION, "Elasticsearch credentials are invalid", "defect")
    if exchange.error == "credential_store":
        return _Issue(FailureKind.AVAILABILITY, "Elasticsearch credentials are temporarily unavailable")
    if exchange.status == 429:
        return _Issue(
            FailureKind.RATE_LIMIT, "Elasticsearch rate limited the request", delay=exchange.retry_after
        )
    if exchange.status == 408 or exchange.status >= 500 or (document_read and exchange.status == 409):
        return _Issue(
            FailureKind.AVAILABILITY, "Elasticsearch is temporarily unavailable", delay=exchange.retry_after
        )
    if exchange.error == "too_large":
        return _Issue(
            FailureKind.RESPONSE_TOO_LARGE,
            "Response exceeded the configured limit",
            "invalidResponse" if read else "",
        )
    if exchange.error:
        return _Issue(FailureKind.TRANSPORT, "Elasticsearch request or response was interrupted")
    return None


def _invalid() -> _Issue:
    return _Issue(FailureKind.VALIDATION, "Invalid Elasticsearch operation input", "defect")


def _rejected(status: int) -> _Issue:
    return _Issue(_wire._rejection_kind(status), f"Elasticsearch rejected HTTP {status}", "providerRejected")


def _invalid_response() -> _Issue:
    return _Issue(FailureKind.PROTOCOL, "Elasticsearch returned unusable data", "invalidResponse")


def _write_issue(exchange: Exchange) -> _Issue:
    if _wire._is_definite_refusal(exchange):
        return _rejected(exchange.status)
    return _Issue(FailureKind.AVAILABILITY, "Elasticsearch did not confirm the write outcome")


def _source_bytes(source: Any, limit: int) -> bytes | None:
    if not isinstance(source, dict):
        return None
    try:
        encoded = json.dumps(source, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    except (UnicodeError, TypeError, ValueError):
        return None
    return encoded if len(encoded) <= limit else None


def _document_path(index: str, document_id: str, action: str = "_doc") -> str:
    return "/" + index + "/" + action + "/" + quote(document_id, safe="$&+:=@")


def _index_metadata(body: bytes) -> tuple[IndexDetails, ...] | None:
    entries = _wire._parse_json(body)
    if not isinstance(entries, dict):
        return None
    details = []
    for name, metadata in sorted(entries.items()):
        if (
            not _wire._valid_index(name)
            or not isinstance(metadata, dict)
            or not {"settings", "aliases", "mappings"} <= metadata.keys()
        ):
            return None
        details.append(IndexDetails(name, metadata))
    return tuple(details)


def _body_object(exchange: Exchange) -> dict[str, Any]:
    body = _wire._parse_json(exchange.body)
    return body if isinstance(body, dict) else {}


def _error_type(body: dict[str, Any]) -> str:
    error = body.get("error")
    return error["type"] if isinstance(error, dict) and isinstance(error.get("type"), str) else ""


class CreateIndexOperation:
    """Bind the createIndex Mutation to an Elasticsearch connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return definitions.CREATE_INDEX_DEFINITION

    def idempotency_key(self, call_id: CallID, input: IndexNameInput) -> IdempotencyKey:
        """Use the stable Dex call ID for this logical write."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: IndexNameInput) -> MutationAttempt[IndexResult]:
        """Execute createIndex and classify the provider outcome."""
        if not _wire._valid_index(input.index):
            return _invalid().mutation("createIndex", IndexResult())
        exchange = await self.client._exchange_path(call, "PUT", "/" + input.index)
        issue = _exchange_issue(exchange)
        if issue:
            return issue.mutation("createIndex", IndexResult())
        body = _body_object(exchange)
        if (exchange.status == 200 and body.get("acknowledged") is True) or (
            exchange.status == 400 and _error_type(body) == "resource_already_exists_exception"
        ):
            return MutationAttempt.branch_result("present", IndexResult(input.index), Receipt())
        issue = (
            _Issue(FailureKind.PROTOCOL, "Elasticsearch did not acknowledge the index operation")
            if exchange.status == 200
            else _write_issue(exchange)
        )
        return issue.mutation("createIndex", IndexResult())


class DeleteIndexOperation:
    """Bind the deleteIndex Mutation to an Elasticsearch connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return definitions.DELETE_INDEX_DEFINITION

    def idempotency_key(self, call_id: CallID, input: IndexNameInput) -> IdempotencyKey:
        """Use the stable Dex call ID for this logical write."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: IndexNameInput) -> MutationAttempt[IndexResult]:
        """Execute deleteIndex and classify the provider outcome."""
        if not _wire._valid_index(input.index):
            return _invalid().mutation("deleteIndex", IndexResult())
        exchange = await self.client._exchange_path(call, "DELETE", "/" + input.index)
        issue = _exchange_issue(exchange)
        if issue:
            return issue.mutation("deleteIndex", IndexResult())
        body = _body_object(exchange)
        if (exchange.status == 200 and body.get("acknowledged") is True) or (
            exchange.status == 404 and _error_type(body) == "index_not_found_exception"
        ):
            return MutationAttempt.branch_result("absent", IndexResult(input.index), Receipt())
        issue = (
            _Issue(FailureKind.PROTOCOL, "Elasticsearch did not acknowledge the index operation")
            if exchange.status == 200
            else _write_issue(exchange)
        )
        return issue.mutation("deleteIndex", IndexResult())


class GetIndexOperation:
    """Bind the getIndex Query to an Elasticsearch connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return definitions.GET_INDEX_DEFINITION

    async def invoke(self, call: Call, input: IndexNameInput) -> QueryAttempt[IndexDetails]:
        """Execute getIndex and classify the provider outcome."""
        if not _wire._valid_index(input.index):
            return _invalid().query("getIndex", IndexDetails())

        exchange = await self.client._exchange_path(call, "GET", "/" + input.index)
        issue = _exchange_issue(exchange, read=True)
        if issue:
            return issue.query("getIndex", IndexDetails())
        if exchange.status == 404:
            return _Issue(FailureKind.NOT_FOUND, "Elasticsearch index was not found", "notFound").query(
                "getIndex", IndexDetails()
            )
        if exchange.status != 200:
            return _rejected(exchange.status).query("getIndex", IndexDetails())
        indices = _index_metadata(exchange.body)
        if indices is None or len(indices) != 1 or indices[0].index != input.index:
            return _invalid_response().query("getIndex", IndexDetails())
        return QueryAttempt.branch_result("found", indices[0], Receipt())


class ListIndicesOperation:
    """Bind the listIndices Query to an Elasticsearch connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return definitions.LIST_INDICES_DEFINITION

    async def invoke(self, call: Call, input: ListIndicesInput) -> QueryAttempt[IndexList]:
        """Execute listIndices and classify the provider outcome."""
        exchange = await self.client._exchange_path(
            call, "GET", "/*?expand_wildcards=open,closed&allow_no_indices=true"
        )
        issue = _exchange_issue(exchange, read=True)
        if issue:
            return issue.query("listIndices", IndexList())
        if exchange.status != 200:
            return _rejected(exchange.status).query("listIndices", IndexList())
        indices = _index_metadata(exchange.body)
        if indices is None:
            return _invalid_response().query("listIndices", IndexList())
        return QueryAttempt.branch_result("found", IndexList(indices), Receipt())


class GetDocumentOperation:
    """Bind the getDocument Query to an Elasticsearch connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return definitions.GET_DOCUMENT_DEFINITION

    async def invoke(self, call: Call, input: GetDocumentInput) -> QueryAttempt[RetrievedDocument]:
        """Execute getDocument and classify the provider outcome."""
        if not _wire._valid_index(input.index) or not _wire._valid_document_id(input.document_id):
            return _invalid().query("getDocument", RetrievedDocument())
        exchange = await self.client._exchange_path(
            call, "GET", _document_path(input.index, input.document_id), document_read=True
        )
        issue = _exchange_issue(exchange, read=True, document_read=True)
        if issue:
            return issue.query("getDocument", RetrievedDocument())
        if exchange.status == 404:
            return _Issue(FailureKind.NOT_FOUND, "Elasticsearch document was not found", "notFound").query(
                "getDocument", RetrievedDocument()
            )
        if exchange.status != 200:
            return _rejected(exchange.status).query("getDocument", RetrievedDocument())
        body = _body_object(exchange)
        if (
            body.get("_index") != input.index
            or body.get("_id") != input.document_id
            or body.get("found") is not True
            or not isinstance(body.get("_source"), dict)
        ):
            return _invalid_response().query("getDocument", RetrievedDocument())
        return QueryAttempt.branch_result(
            "found", RetrievedDocument(input.index, input.document_id, body["_source"]), Receipt()
        )


class CreateDocumentOperation:
    """Bind the createDocument Mutation to an Elasticsearch connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return definitions.CREATE_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateDocumentInput) -> IdempotencyKey:
        """Use the stable Dex call ID for this logical write."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateDocumentInput) -> MutationAttempt[IndexedDocument]:
        """Execute createDocument and classify the provider outcome."""
        source = _source_bytes(input.source, self.client.max_document_bytes)
        if source is None or not _wire._valid_index(input.index):
            return _invalid().mutation("createDocument", IndexedDocument())
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _Issue(
                FailureKind.LOCAL_DEFECT, "Document dispatch fence is unavailable", "defect"
            ).mutation("createDocument", IndexedDocument())
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _create_retry("Document checkpoint cannot be trusted")
        document_id = decision.marker.provider_id if decision.marker else ""
        if document_id:
            response = await self.client._exchange_path(
                call, "GET", _document_path(input.index, document_id), document_read=True
            )
            issue = _exchange_issue(response, document_read=True)
            if issue:
                return (
                    _create_retry("Generated ID cannot be verified")
                    if issue.branch
                    else issue.mutation("createDocument", IndexedDocument())
                )
            body = _body_object(response)
            if (
                response.status == 200
                and body.get("_index") == input.index
                and body.get("_id") == document_id
                and body.get("found") is True
            ):
                return MutationAttempt.branch_result(
                    "created", IndexedDocument(input.index, document_id), Receipt()
                )
            if response.status != 404:
                return _Issue(FailureKind.PROTOCOL, "Document read-back is inconclusive").mutation(
                    "createDocument", IndexedDocument()
                )
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _create_uncertain()

        async def send(_deadline: datetime) -> Exchange:
            return await self.client._exchange_path(call, "POST", "/" + input.index + "/_doc", source)

        try:
            response = await fence.dispatch(send)
        except WriteWindowTimeoutError:
            return _create_retry("Document dispatch timed out")
        except Exception:
            return _create_retry("Document dispatch could not be confirmed")
        issue = _exchange_issue(response)
        if issue:
            if response.error == "credentials" and decision.prior_send_upper_bound:
                return MutationAttempt.retry(issue.failure("createDocument"))
            if response.error == "credentials" or response.status in (429, 503):
                try:
                    await fence.record_can_resend()
                except Exception:
                    return _create_retry("Document resend checkpoint is unavailable")
            return issue.mutation("createDocument", IndexedDocument())
        body = _body_object(response)
        if response.status != 201:
            error = body.get("error")
            if (
                decision.prior_send_upper_bound == 0
                and response.status in (400, 401, 403, 404, 411, 413, 414, 415, 422)
                and _error_type(body)
                and isinstance(error, dict)
                and isinstance(error.get("reason"), str)
                and error["reason"]
                and body.get("_id") in (None, "")
            ):
                try:
                    await fence.record_can_resend()
                except Exception:
                    return _create_retry("Document refusal checkpoint is unavailable")
                return _rejected(response.status).mutation("createDocument", IndexedDocument())
            if decision.prior_send_upper_bound + 1 >= call.max_sends:
                return _create_uncertain()
            return _create_retry("Document creation outcome is unknown")
        created_id = body.get("_id")
        if (
            body.get("_index") != input.index
            or not isinstance(created_id, str)
            or not _wire._valid_document_id(created_id)
            or body.get("result") != "created"
        ):
            return _Issue(FailureKind.PROTOCOL, "Document creation confirmation is unusable").mutation(
                "createDocument", IndexedDocument()
            )
        try:
            await fence.record_provider_id(created_id)
        except Exception:
            return _create_retry("Document ID checkpoint is unavailable")
        return MutationAttempt.branch_result("created", IndexedDocument(input.index, created_id), Receipt())


class UpdateDocumentOperation:
    """Bind the updateDocument Mutation to an Elasticsearch connection."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return definitions.UPDATE_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateDocumentInput) -> IdempotencyKey:
        """Use the stable Dex call ID for this logical write."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateDocumentInput) -> MutationAttempt[IndexedDocument]:
        """Execute updateDocument and classify the provider outcome."""
        fields = _source_bytes(input.fields, self.client.max_document_bytes)
        if (
            fields is None
            or not _wire._valid_index(input.index)
            or not _wire._valid_document_id(input.document_id)
        ):
            return _invalid().mutation("updateDocument", IndexedDocument())
        exchange = await self.client._exchange_path(
            call,
            "POST",
            _document_path(input.index, input.document_id, "_update"),
            b'{"doc":' + fields + b"}",
        )
        issue = _exchange_issue(exchange)
        if issue:
            return issue.mutation("updateDocument", IndexedDocument())
        if exchange.status == 404 and _wire._is_definite_refusal(exchange):
            return _Issue(
                FailureKind.NOT_FOUND, "Elasticsearch document or index was not found", "notFound"
            ).mutation("updateDocument", IndexedDocument())
        if exchange.status != 200:
            return _write_issue(exchange).mutation("updateDocument", IndexedDocument())
        body = _body_object(exchange)
        if (
            body.get("_index") != input.index
            or body.get("_id") != input.document_id
            or body.get("result") not in ("updated", "noop")
        ):
            return _Issue(FailureKind.PROTOCOL, "Elasticsearch update confirmation is unusable").mutation(
                "updateDocument", IndexedDocument()
            )
        return MutationAttempt.branch_result(
            "updated", IndexedDocument(input.index, input.document_id), Receipt()
        )


def _create_retry(message: str) -> MutationAttempt[IndexedDocument]:
    return _Issue(FailureKind.AVAILABILITY, message).mutation("createDocument", IndexedDocument())


def _create_uncertain() -> MutationAttempt[IndexedDocument]:
    failure = Failure(
        FailureKind.AVAILABILITY,
        "elasticsearch",
        "createDocument",
        "Document creation cannot be confirmed after the send cap",
    )
    return MutationAttempt.uncertain(IndexedDocument(), failure, Receipt())
