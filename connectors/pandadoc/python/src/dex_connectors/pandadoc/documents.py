# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Document search and repeat-safe or fenced PandaDoc writes."""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable
from datetime import datetime
from functools import partial
from ipaddress import ip_address
from typing import TypeVar
from urllib.parse import urlencode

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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions as defs
from .client import Client, _document_path, _Exchange, _valid_document_id
from .models import (
    CreateDocumentInput,
    DeleteDocumentInput,
    DocumentAction,
    DocumentPage,
    DocumentRecipient,
    DocumentStatus,
    ListDocumentsInput,
    SendDocumentInput,
    UpdateDocumentInput,
)

_Output = TypeVar("_Output")


class ListDocumentsOperation:
    """Search one bounded page of document status records."""

    def __init__(self, client: Client) -> None:
        """Bind the PandaDoc client."""
        if client is None:
            raise TypeError("PandaDoc client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated document list contract."""
        return defs.LIST_DOCUMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListDocumentsInput) -> QueryAttempt[DocumentPage]:
        """Validate page bounds and search by name or reference number."""
        operation = "listDocuments"
        count, page = input.count or 50, input.page or 1
        if not 1 <= count <= 100 or page < 1 or not _bounded_text(input.query, 256):
            return _list_branch("defect", FailureKind.VALIDATION, "count, page, or search query is invalid")
        params = {"count": str(count), "page": str(page)}
        if input.query:
            params["q"] = input.query
        response = await self.client._request(call, "GET", "/documents?" + urlencode(params))
        if response.error == "credential":
            return _list_branch("defect", FailureKind.AUTHENTICATION, "connection credentials are invalid")
        if response.error == "request":
            return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT, "provider request failed"))
        if response.status == 429 or response.status == 408 or response.status >= 500:
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return QueryAttempt.retry(
                _failure(operation, kind, "provider is unavailable"), response.retry_after
            )
        if response.status != 200:
            return _list_branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "provider rejected the request"
            )
        if response.error == "too_large":
            return _list_branch(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "provider response was too large"
            )
        if response.error:
            return QueryAttempt.retry(
                _failure(operation, FailureKind.TRANSPORT, "provider response was interrupted")
            )
        try:
            result = _page(response.body)
        except (ValueError, UnicodeError):
            return _list_branch("invalidResponse", FailureKind.PROTOCOL, "document page was malformed")
        return QueryAttempt.branch_result("listed", result, Receipt())


class UpdateDocumentOperation:
    """Set an absolute draft name."""

    def __init__(self, client: Client) -> None:
        """Bind the PandaDoc client."""
        if client is None:
            raise TypeError("PandaDoc client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated update contract."""
        return defs.UPDATE_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: UpdateDocumentInput) -> IdempotencyKey:
        """Use the stable Dex call identity."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpdateDocumentInput) -> MutationAttempt[DocumentAction]:
        """Replace a document's name without coercing or trimming it."""
        operation = "updateDocument"
        if (
            not _valid_document_id(input.document_id)
            or not input.name.strip()
            or not _bounded_text(input.name, 256)
        ):
            return _write_branch(
                operation,
                "defect",
                DocumentAction(),
                FailureKind.VALIDATION,
                "document ID and bounded name are required",
            )
        request = await self.client._prepare(
            call, "PATCH", _document_path(input.document_id), _encode({"name": input.name})
        )
        return await _safe_write(self.client, request, operation, input.document_id, "updated")


class DeleteDocumentOperation:
    """Remove one document and accept a confirmed absence."""

    def __init__(self, client: Client) -> None:
        """Bind the PandaDoc client."""
        if client is None:
            raise TypeError("PandaDoc client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deletion contract."""
        return defs.DELETE_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: DeleteDocumentInput) -> IdempotencyKey:
        """Use the stable Dex call identity."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteDocumentInput) -> MutationAttempt[DocumentAction]:
        """Delete the selected document by ID."""
        operation = "deleteDocument"
        if not _valid_document_id(input.document_id):
            return _write_branch(
                operation, "defect", DocumentAction(), FailureKind.VALIDATION, "document ID is required"
            )
        request = await self.client._prepare(call, "DELETE", _document_path(input.document_id), None)
        return await _safe_write(self.client, request, operation, input.document_id, "deleted")


class CreateDocumentOperation:
    """Create a template-based document using searchable call metadata."""

    def __init__(self, client: Client) -> None:
        """Bind the PandaDoc client."""
        if client is None:
            raise TypeError("PandaDoc client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated creation contract."""
        return defs.CREATE_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: CreateDocumentInput) -> IdempotencyKey:
        """Use the stable Dex call identity as the search marker."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateDocumentInput) -> MutationAttempt[DocumentStatus]:
        """Create a document or confirm the sole match for the call marker."""
        operation = "createDocument"
        zero = DocumentStatus()
        if (
            not _valid_document_id(input.template_id)
            or not input.name.strip()
            or not _bounded_text(input.name, 256)
            or not input.recipients
        ):
            return _write_branch(
                operation,
                "defect",
                zero,
                FailureKind.VALIDATION,
                "template ID, name, and recipients are required",
            )
        if not all(_valid_recipient(recipient) for recipient in input.recipients):
            return _write_branch(
                operation,
                "defect",
                zero,
                FailureKind.VALIDATION,
                "each recipient needs an email and template role",
            )
        key = str(call.idempotency_key or "")
        payload = _encode(
            {
                "template_uuid": input.template_id,
                "name": input.name,
                "recipients": [
                    {"email": recipient.email, "role": recipient.role} for recipient in input.recipients
                ],
                "metadata": {"dex_call_id": key},
            }
        )
        return await _limited_write(
            self.client,
            call,
            operation,
            "/documents",
            payload,
            "created",
            zero,
            _created_document,
            partial(self._read_back, call, key),
        )

    async def _read_back(self, call: Call, key: str) -> DocumentStatus | None:
        query = urlencode({"count": "2", "metadata_dex_call_id": key, "page": "1"})
        response = await self.client._request(call, "GET", "/documents?" + query)
        if response.status != 200 or response.error:
            return None
        try:
            results = _page(response.body).results
            return results[0] if len(results) == 1 and results[0].id else None
        except (ValueError, UnicodeError):
            return None


class SendDocumentOperation:
    """Send a draft and bound possible duplicate notifications."""

    def __init__(self, client: Client) -> None:
        """Bind the PandaDoc client."""
        if client is None:
            raise TypeError("PandaDoc client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated send contract."""
        return defs.SEND_DOCUMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: SendDocumentInput) -> IdempotencyKey:
        """Use the stable local checkpoint identity."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: SendDocumentInput) -> MutationAttempt[DocumentAction]:
        """Send a draft and confirm only an empty 204 receipt."""
        operation = "sendDocument"
        zero = DocumentAction()
        if (
            not _valid_document_id(input.document_id)
            or not _bounded_text(input.subject, 256)
            or not _bounded_text(input.message, 4096)
        ):
            return _write_branch(
                operation,
                "defect",
                zero,
                FailureKind.VALIDATION,
                "document ID, subject, or message is invalid",
            )
        payload = _encode({"subject": input.subject, "message": input.message, "silent": input.silent})
        return await _limited_write(
            self.client,
            call,
            operation,
            _document_path(input.document_id) + "/send",
            payload,
            "sent",
            zero,
            partial(_sent_document, input.document_id),
        )


def _valid_recipient(recipient: DocumentRecipient) -> bool:
    if not recipient.role.strip() or not _valid_utf8(recipient.role) or not _valid_utf8(recipient.email):
        return False
    local, separator, domain = recipient.email.partition("@")
    if not separator or not _dot_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]") and "%" not in domain:
        try:
            ip_address(domain[1:-1])
        except ValueError:
            return False
        return True
    return _dot_atom(domain)


def _dot_atom(value: str) -> bool:
    return all(
        part
        and all(ord(char) >= 128 or 33 <= ord(char) <= 126 and char not in '()<>[]:;@\\,"' for char in part)
        for part in value.split(".")
    )


def _valid_utf8(value: str) -> bool:
    try:
        value.encode()
    except UnicodeError:
        return False
    return True


def _bounded_text(value: str, maximum: int) -> bool:
    try:
        return len(value.encode()) <= maximum
    except UnicodeError:
        return False


def _encode(payload: object) -> bytes:
    return json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("provider JSON must be an object")
    return value


def _text(document: dict[str, object], key: str) -> str:
    value = document.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("provider text field is invalid")
    return value


def _document(value: object) -> DocumentStatus:
    document = _object(value)
    return DocumentStatus(_text(document, "id"), _text(document, "name"), _text(document, "status"))


def _page(body: bytes) -> DocumentPage:
    document = _object(json.loads(body))
    items = document.get("results")
    count = document.get("count")
    if count is None:
        count = 0
    if not isinstance(items, list) or type(count) is not int:
        raise ValueError("document page is invalid")
    return DocumentPage(tuple(_document(item) for item in items), count)


def _created_document(response: _Exchange) -> DocumentStatus:
    envelope = _object(json.loads(response.body))
    result = _document(envelope)
    if not result.id or envelope.get("error") is not None:
        raise ValueError("document creation receipt is contradictory")
    return result


def _sent_document(document_id: str, response: _Exchange) -> DocumentAction:
    if response.status != 204 or response.body:
        raise ValueError("send receipt is unconfirmed")
    return DocumentAction(document_id)


def _definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        document = _object(json.loads(response.body))
        return not _text(document, "id") and bool(_text(_object(document.get("error")), "message").strip())
    except (ValueError, UnicodeError):
        return False


async def _safe_write(
    client: Client,
    request: httpx.Request | _Exchange,
    operation: str,
    document_id: str,
    success: str,
) -> MutationAttempt[DocumentAction]:
    zero = DocumentAction()
    if isinstance(request, _Exchange):
        return _write_branch(
            operation, "defect", zero, FailureKind.AUTHENTICATION, "connection credentials are invalid"
        )
    response = await client._send_prepared(request)
    status = response.status
    if status == 429:
        return _write_retry(
            operation, FailureKind.RATE_LIMIT, "provider rate limited the request", response.retry_after
        )
    if response.error == "request" or status == 408 or status >= 500:
        return _write_retry(
            operation, FailureKind.AVAILABILITY, "provider update outcome is unknown", response.retry_after
        )
    if status == 404 and _definite_refusal(response):
        if success == "deleted":
            return MutationAttempt.branch_result(success, DocumentAction(document_id), Receipt())
        return _write_branch(operation, "notFound", zero, FailureKind.NOT_FOUND, "document was not found")
    if status != 204:
        if _definite_refusal(response):
            return _write_branch(
                operation,
                "providerRejected",
                zero,
                FailureKind.PROVIDER_REJECTION,
                "provider rejected the document action",
            )
        return _write_retry(
            operation, FailureKind.TRANSPORT, "document action outcome is unknown", response.retry_after
        )
    if response.error or response.body:
        return _write_retry(
            operation, FailureKind.PROTOCOL, "document action receipt is unreadable or contradictory"
        )
    return MutationAttempt.branch_result(success, DocumentAction(document_id), Receipt())


async def _limited_write(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    payload: bytes,
    success: str,
    zero: _Output,
    decode: Callable[[_Exchange], _Output],
    read_back: Callable[[], Awaitable[_Output | None]] | None = None,
) -> MutationAttempt[_Output]:
    definition = defs.CREATE_DOCUMENT_DEFINITION if read_back is not None else defs.SEND_DOCUMENT_DEFINITION
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _write_branch(
            operation, "defect", zero, FailureKind.LOCAL_DEFECT, "dispatch fence could not be constructed"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _write_retry(operation, FailureKind.AVAILABILITY, "dispatch checkpoint is unreadable")
    if decision.kind in (DecisionKind.READ_BACK_REQUIRED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
        if read_back is not None:
            recovered = await read_back()
            if recovered is not None:
                return MutationAttempt.branch_result(success, recovered, Receipt())
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _unknown_write(operation, zero, False)
    prior = decision.prior_send_upper_bound
    request = await client._prepare(call, "POST", path, payload)
    if isinstance(request, _Exchange):
        if prior:
            return _write_retry(
                operation, FailureKind.AUTHENTICATION, "credentials are unavailable for read-back or resend"
            )
        try:
            await fence.record_not_sent()
        except CheckpointError:
            return _write_retry(operation, FailureKind.AVAILABILITY, "no-send checkpoint failed")
        return _write_branch(
            operation, "defect", zero, FailureKind.AUTHENTICATION, "connection credentials are invalid"
        )
    try:
        response = await fence.dispatch(partial(_dispatch, client, request))
    except (CheckpointError, InsufficientAttemptTimeError, DispatchNotAllowedError):
        return _write_retry(operation, FailureKind.AVAILABILITY, "provider request could not be checkpointed")
    except TimeoutError:
        response = _Exchange(error="request")
    can_retry = prior + 1 < call.max_sends or read_back is not None
    return await _limited_response(fence, operation, response, zero, success, decode, prior, can_retry)


async def _dispatch(client: Client, request: httpx.Request, _deadline: datetime) -> _Exchange:
    return await client._send_prepared(request)


async def _limited_response(
    fence: Fence,
    operation: str,
    response: _Exchange,
    zero: _Output,
    success: str,
    decode: Callable[[_Exchange], _Output],
    prior: int,
    can_retry: bool,
) -> MutationAttempt[_Output]:
    status = response.status
    if response.error == "request" or not status:
        return _unknown_write(operation, zero, can_retry)
    if status in (429, 503):
        if not await _record_resend(fence):
            return _write_retry(operation, FailureKind.AVAILABILITY, "retry checkpoint failed")
        kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
        return _write_retry(operation, kind, "provider asked to retry the write", response.retry_after)
    if status >= 500 or status == 408:
        return _unknown_write(operation, zero, can_retry)
    if not 200 <= status < 300:
        if prior or not _definite_refusal(response):
            return _unknown_write(operation, zero, can_retry)
        if not await _record_resend(fence):
            return _write_retry(operation, FailureKind.AVAILABILITY, "refusal checkpoint failed")
        if status == 404 and operation == "sendDocument":
            return _write_branch(operation, "notFound", zero, FailureKind.NOT_FOUND, "document was not found")
        return _write_branch(
            operation, "providerRejected", zero, FailureKind.PROVIDER_REJECTION, "provider rejected the write"
        )
    if response.error:
        return _unknown_write(operation, zero, can_retry)
    try:
        value = decode(response)
    except (ValueError, UnicodeError):
        return _unknown_write(operation, zero, can_retry)
    return MutationAttempt.branch_result(success, value, Receipt())


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "pandadoc", operation, message)


def _list_branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[DocumentPage]:
    return QueryAttempt.branch_result(
        branch, DocumentPage(), Receipt(), _failure("listDocuments", kind, message)
    )


def _write_branch(
    operation: str, branch: str, zero: _Output, kind: FailureKind, message: str
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, zero, Receipt(), _failure(operation, kind, message))


def _write_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[_Output]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _unknown_write(operation: str, zero: _Output, can_retry: bool) -> MutationAttempt[_Output]:
    if can_retry:
        return _write_retry(operation, FailureKind.TRANSPORT, "provider write outcome is unknown")
    return MutationAttempt.uncertain(
        zero, _failure(operation, FailureKind.TRANSPORT, "provider write may have succeeded"), Receipt()
    )
