# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Dropbox Sign request and template operations with Go-compatible provider decisions."""

import ipaddress
import json
import unicodedata
from collections.abc import Callable
from datetime import datetime
from typing import Any, TypeVar
from urllib.parse import urlencode, urlsplit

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
    CANCEL_INCOMPLETE_SIGNATURE_REQUEST_DEFINITION,
    DELETE_TEMPLATE_DEFINITION,
    GET_TEMPLATE_DEFINITION,
    LIST_SIGNATURE_REQUESTS_DEFINITION,
    LIST_TEMPLATES_DEFINITION,
    REMIND_SIGNATURE_REQUEST_DEFINITION,
    SEND_SIGNATURE_REQUEST_DEFINITION,
    SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_DEFINITION,
    UPDATE_SIGNER_NAME_DEFINITION,
)
from .client import (
    Client,
    _decode_signature_request,
    _escape_path_segment,
    _Exchange,
    _valid_signature_request_id,
)
from .models import (
    CancellationQueued,
    DeletedTemplate,
    GetSignatureRequestInput,
    ListSignatureRequestsInput,
    ListTemplatesInput,
    RemindSignatureRequestInput,
    SendSignatureRequestInput,
    SendSignatureRequestWithTemplateInput,
    SignatureRequestPage,
    SignatureRequestSigner,
    SignatureRequestStatus,
    TemplateIdentityInput,
    TemplateMetadata,
    TemplatesPage,
    UpdatedSignerName,
    UpdateSignerNameInput,
)


class ListSignatureRequestsOperation:
    """List one page of Dropbox Sign signature requests."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LIST_SIGNATURE_REQUESTS_DEFINITION

    async def invoke(
        self, call: Call, input: ListSignatureRequestsInput
    ) -> QueryAttempt[SignatureRequestPage]:
        """List one page of Dropbox Sign signature requests."""
        return await _list_signature_requests(self._client, call, input)


class SendSignatureRequestOperation:
    """Send public documents to the selected signers."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return SEND_SIGNATURE_REQUEST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: SendSignatureRequestInput
    ) -> MutationAttempt[SignatureRequestStatus]:
        """Send public documents to the selected signers."""
        return await _send_signature_request(self._client, call, input)


class SendSignatureRequestWithTemplateOperation:
    """Send a Dropbox Sign request using templates."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: SendSignatureRequestWithTemplateInput
    ) -> MutationAttempt[SignatureRequestStatus]:
        """Send a Dropbox Sign request using templates."""
        return await _send_signature_request_with_template(self._client, call, input)


class CancelIncompleteSignatureRequestOperation:
    """Queue cancellation of an incomplete signature request."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return CANCEL_INCOMPLETE_SIGNATURE_REQUEST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: GetSignatureRequestInput
    ) -> MutationAttempt[CancellationQueued]:
        """Queue cancellation of an incomplete signature request."""
        return await _cancel_incomplete_signature_request(self._client, call, input)


class RemindSignatureRequestOperation:
    """Remind one signer about an open request."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return REMIND_SIGNATURE_REQUEST_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: RemindSignatureRequestInput
    ) -> MutationAttempt[SignatureRequestStatus]:
        """Remind one signer about an open request."""
        return await _remind_signature_request(self._client, call, input)


class UpdateSignerNameOperation:
    """Replace the display name of one signer."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return UPDATE_SIGNER_NAME_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateSignerNameInput) -> MutationAttempt[UpdatedSignerName]:
        """Replace the display name of one signer."""
        return await _update_signer_name(self._client, call, input)


class ListTemplatesOperation:
    """List one page of Dropbox Sign templates."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return LIST_TEMPLATES_DEFINITION

    async def invoke(self, call: Call, input: ListTemplatesInput) -> QueryAttempt[TemplatesPage]:
        """List one page of Dropbox Sign templates."""
        return await _list_templates(self._client, call, input)


class GetTemplateOperation:
    """Read one template and its signer roles."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return GET_TEMPLATE_DEFINITION

    async def invoke(self, call: Call, input: TemplateIdentityInput) -> QueryAttempt[TemplateMetadata]:
        """Read one template and its signer roles."""
        return await _get_template(self._client, call, input)


class DeleteTemplateOperation:
    """Permanently delete one Dropbox Sign template."""

    def __init__(self, client: Client) -> None:
        """Bind the authenticated client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return DELETE_TEMPLATE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID across attempts."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: TemplateIdentityInput) -> MutationAttempt[DeletedTemplate]:
        """Permanently delete one Dropbox Sign template."""
        return await _delete_template(self._client, call, input)


Output = TypeVar("Output")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


async def _list_signature_requests(
    client: Client,
    call: Call,
    input: ListSignatureRequestsInput,
) -> QueryAttempt[SignatureRequestPage]:
    return await _read_page(
        client,
        call,
        "listSignatureRequests",
        "/signature_request/list",
        input,
        SignatureRequestPage(),
        _signature_page,
    )


async def _list_templates(
    client: Client,
    call: Call,
    input: ListTemplatesInput,
) -> QueryAttempt[TemplatesPage]:
    return await _read_page(
        client,
        call,
        "listTemplates",
        "/template/list",
        input,
        TemplatesPage(),
        _templates_page,
    )


async def _get_template(
    client: Client,
    call: Call,
    input: TemplateIdentityInput,
) -> QueryAttempt[TemplateMetadata]:
    operation = "getTemplate"
    if not _valid_signature_request_id(input.template_id):
        return _query_branch(operation, "defect", TemplateMetadata(), FailureKind.VALIDATION)
    response = await client._exchange(call, "GET", "/template/" + _escape_path_segment(input.template_id))
    return _read_response(
        operation,
        response,
        "found",
        TemplateMetadata(),
        lambda doc: _template_by_id(doc, input.template_id),
        handles_not_found=True,
    )


async def _read_page(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    input: ListSignatureRequestsInput | ListTemplatesInput,
    empty: Output,
    decode: Callable[[Any], Output],
) -> QueryAttempt[Output]:
    if (
        type(input.page) is not int
        or input.page < 0
        or type(input.page_size) is not int
        or not 0 <= input.page_size <= 100
        or not _text_within(input.query, 1000)
        or "\r" in input.query
        or "\n" in input.query
    ):
        return _query_branch(operation, "defect", empty, FailureKind.VALIDATION)
    parameters: dict[str, int | str] = {"page": input.page or 1, "page_size": input.page_size or 20}
    if input.query:
        parameters["query"] = input.query
    response = await client._exchange(call, "GET", path + "?" + urlencode(parameters))
    return _read_response(operation, response, "listed", empty, decode)


def _read_response(
    operation: str,
    response: _Exchange,
    branch: str,
    empty: Output,
    decode: Callable[[Any], Output],
    *,
    handles_not_found: bool = False,
) -> QueryAttempt[Output]:
    if response.error == "credential":
        return _query_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if response.error == "request":
        return QueryAttempt.retry(_cause(operation, FailureKind.TRANSPORT))
    status = response.status
    if _temporary_status(status):
        return QueryAttempt.retry(_cause(operation, _retry_kind(status)), response.retry_after)
    if status == 404 and handles_not_found:
        return _query_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
    if status != 200:
        return _query_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if response.error == "too_large":
        return _query_branch(operation, "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE)
    if response.error:
        return QueryAttempt.retry(_cause(operation, FailureKind.TRANSPORT))
    try:
        return QueryAttempt.branch_result(branch, decode(_json(response.body)), Receipt())
    except ValueError:
        return _query_branch(operation, "invalidResponse", empty, FailureKind.PROTOCOL)


async def _send_signature_request(
    client: Client,
    call: Call,
    input: SendSignatureRequestInput,
) -> MutationAttempt[SignatureRequestStatus]:
    operation = "sendSignatureRequest"
    if (
        not 1 <= len(input.file_urls) <= 10
        or not all(_public_document_url(url) for url in input.file_urls)
        or not _valid_signers(input.signers, False)
        or not input.title
        or not _valid_message(input.title, input.subject, input.message)
    ):
        return _mutation_branch(operation, "defect", SignatureRequestStatus(), FailureKind.VALIDATION)
    return await _limited_action(
        client,
        call,
        SEND_SIGNATURE_REQUEST_DEFINITION,
        "/signature_request/send",
        "sent",
        {"file_urls": input.file_urls, **_send_payload(input, False)},
        confirms_by_id=True,
    )


async def _send_signature_request_with_template(
    client: Client,
    call: Call,
    input: SendSignatureRequestWithTemplateInput,
) -> MutationAttempt[SignatureRequestStatus]:
    operation = "sendSignatureRequestWithTemplate"
    if (
        not 1 <= len(input.template_ids) <= 10
        or not all(_valid_signature_request_id(id) for id in input.template_ids)
        or not _valid_signers(input.signers, True)
        or not _valid_message(input.title, input.subject, input.message)
    ):
        return _mutation_branch(operation, "defect", SignatureRequestStatus(), FailureKind.VALIDATION)
    return await _limited_action(
        client,
        call,
        SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_DEFINITION,
        "/signature_request/send_with_template",
        "sent",
        {"template_ids": input.template_ids, **_send_payload(input, True)},
        confirms_by_id=True,
    )


async def _remind_signature_request(
    client: Client,
    call: Call,
    input: RemindSignatureRequestInput,
) -> MutationAttempt[SignatureRequestStatus]:
    operation = "remindSignatureRequest"
    if not _valid_signature_request_id(input.signature_request_id) or not _valid_email(input.email_address):
        return _mutation_branch(operation, "defect", SignatureRequestStatus(), FailureKind.VALIDATION)
    request_id = input.signature_request_id
    return await _limited_action(
        client,
        call,
        REMIND_SIGNATURE_REQUEST_DEFINITION,
        "/signature_request/remind/" + _escape_path_segment(request_id),
        "reminded",
        {"email_address": input.email_address},
        expected_id=request_id,
    )


async def _cancel_incomplete_signature_request(
    client: Client,
    call: Call,
    input: GetSignatureRequestInput,
) -> MutationAttempt[CancellationQueued]:
    operation = "cancelIncompleteSignatureRequest"
    if not _valid_signature_request_id(input.signature_request_id):
        return _mutation_branch(operation, "defect", CancellationQueued(), FailureKind.VALIDATION)
    response = await client._exchange(
        call,
        "POST",
        "/signature_request/cancel/" + _escape_path_segment(input.signature_request_id),
    )
    return _repeatable_action(
        operation,
        response,
        "queued",
        CancellationQueued(),
        lambda _: CancellationQueued(input.signature_request_id, True),
        distinguish_rate_limit=False,
    )


async def _delete_template(
    client: Client,
    call: Call,
    input: TemplateIdentityInput,
) -> MutationAttempt[DeletedTemplate]:
    operation = "deleteTemplate"
    if not _valid_signature_request_id(input.template_id):
        return _mutation_branch(operation, "defect", DeletedTemplate(), FailureKind.VALIDATION)
    response = await client._exchange(
        call, "POST", "/template/delete/" + _escape_path_segment(input.template_id)
    )
    return _repeatable_action(
        operation,
        response,
        "deleted",
        DeletedTemplate(),
        lambda _: DeletedTemplate(input.template_id, True),
        absent_is_success=True,
    )


async def _update_signer_name(
    client: Client,
    call: Call,
    input: UpdateSignerNameInput,
) -> MutationAttempt[UpdatedSignerName]:
    operation = "updateSignerName"
    if (
        not _valid_signature_request_id(input.signature_request_id)
        or not _valid_signature_request_id(input.signature_id)
        or not _valid_signer_name(input.name)
    ):
        return _mutation_branch(operation, "defect", UpdatedSignerName(), FailureKind.VALIDATION)
    request_id = input.signature_request_id
    response = await client._exchange(
        call,
        "POST",
        "/signature_request/update/" + _escape_path_segment(request_id),
        form={"signature_id": input.signature_id, "name": input.name},
    )

    def decode(body: bytes) -> UpdatedSignerName:
        request = _document(_document(_json(body)).get("signature_request"))
        if request.get("signature_request_id") != request_id:
            raise ValueError("Dropbox Sign returned an unexpected signature request")
        return UpdatedSignerName(request_id, True)

    return _repeatable_action(
        operation,
        response,
        "updated",
        UpdatedSignerName(),
        decode,
        use_size_failure=True,
    )


def _repeatable_action(
    operation: str,
    response: _Exchange,
    branch: str,
    empty: Output,
    decode: Callable[[bytes], Output],
    *,
    distinguish_rate_limit: bool = True,
    absent_is_success: bool = False,
    use_size_failure: bool = False,
) -> MutationAttempt[Output]:
    if response.error == "credential":
        return _mutation_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if response.error == "request":
        return _retry_action(operation, FailureKind.TRANSPORT)
    status = response.status
    if _temporary_status(status):
        kind = _retry_kind(status) if distinguish_rate_limit else FailureKind.AVAILABILITY
        return _retry_action(operation, kind, response.retry_after)
    if status != 200 and not (status == 404 and absent_is_success):
        if not _definite_refusal(response):
            return _retry_action(operation, FailureKind.AVAILABILITY, response.retry_after)
        if status == 404:
            return _mutation_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
        return _mutation_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if use_size_failure and response.error == "too_large":
        return _retry_action(operation, FailureKind.RESPONSE_TOO_LARGE, response.retry_after)
    if response.error:
        return _retry_action(operation, FailureKind.TRANSPORT)
    try:
        return MutationAttempt.branch_result(branch, decode(response.body), Receipt())
    except ValueError:
        return _retry_action(operation, FailureKind.PROTOCOL, response.retry_after)


async def _limited_action(
    client: Client,
    call: Call,
    definition: MutationDefinition,
    path: str,
    branch: str,
    payload: dict[str, Any],
    *,
    confirms_by_id: bool = False,
    expected_id: str = "",
) -> MutationAttempt[SignatureRequestStatus]:
    operation = definition.operation.operation_id
    empty = SignatureRequestStatus()
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_branch(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry_action(operation, FailureKind.AVAILABILITY)
    provider_id = decision.marker.provider_id if decision.marker else ""
    if confirms_by_id and provider_id:
        result = await _read_back(client, call, operation, branch, provider_id)
        if result is not None:
            return result
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _uncertain(operation)

    async def send(deadline: datetime) -> _Exchange:
        return await client._exchange(call, "POST", path, payload=payload, deadline=deadline)

    try:
        response = await fence.dispatch(send)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
        return _retry_action(operation, FailureKind.AVAILABILITY)
    prior_sends = decision.prior_send_upper_bound
    return await _classify_limited_action(
        operation,
        fence,
        response,
        branch,
        expected_id,
        confirms_by_id,
        prior_sends,
        prior_sends + 1 >= call.max_sends,
    )


async def _classify_limited_action(
    operation: str,
    fence: Fence,
    response: _Exchange,
    branch: str,
    expected_id: str,
    confirms_by_id: bool,
    prior_sends: int,
    at_cap: bool,
) -> MutationAttempt[SignatureRequestStatus]:
    if response.error == "credential":
        if prior_sends:
            return _retry_action(operation, FailureKind.AVAILABILITY)
        await _record_can_resend(fence)
        return _mutation_branch(operation, "defect", SignatureRequestStatus(), FailureKind.AUTHENTICATION)
    status = response.status
    if status in (429, 503):
        if not await _record_can_resend(fence):
            return _retry_action(operation, FailureKind.AVAILABILITY)
        return _retry_action(operation, _retry_kind(status), response.retry_after)
    if response.error or status == 408 or status >= 500:
        return _retry_action(operation, FailureKind.AVAILABILITY, response.retry_after)
    if status not in (200, 201):
        if prior_sends or not _definite_refusal(response):
            return (
                _uncertain(operation)
                if at_cap
                else _retry_action(
                    operation,
                    FailureKind.AVAILABILITY,
                    response.retry_after,
                )
            )
        if not await _record_can_resend(fence):
            return _retry_action(operation, FailureKind.AVAILABILITY)
        return _mutation_branch(
            operation,
            "providerRejected",
            SignatureRequestStatus(),
            FailureKind.PROVIDER_REJECTION,
        )
    try:
        request = _document(_document(_json(response.body)).get("signature_request"))
        value = _status(request, validates_id=True)
        if expected_id and expected_id != value.id:
            raise ValueError("Dropbox Sign returned an unexpected signature request")
    except ValueError:
        return _retry_action(operation, FailureKind.PROTOCOL)
    if confirms_by_id:
        try:
            await fence.record_provider_id(value.id)
        except CheckpointError:
            return _retry_action(operation, FailureKind.AVAILABILITY)
    return MutationAttempt.branch_result(branch, value, Receipt())


async def _read_back(
    client: Client,
    call: Call,
    operation: str,
    branch: str,
    provider_id: str,
) -> MutationAttempt[SignatureRequestStatus] | None:
    response = await client._exchange(call, "GET", "/signature_request/" + _escape_path_segment(provider_id))
    if response.error or response.status == 429 or response.status >= 500:
        return _retry_action(operation, FailureKind.AVAILABILITY, response.retry_after)
    if response.status == 404:
        return None
    if response.status == 200:
        try:
            value = _decode_signature_request(response.body, provider_id)
            return MutationAttempt.branch_result(branch, value, Receipt())
        except ValueError:
            pass
    return _retry_action(operation, FailureKind.PROTOCOL)


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
        return True
    except (CheckpointError, DispatchNotAllowedError):
        return False


def _definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        document = _document(_json(response.body))
        error = _document(document.get("error"))
        return (
            "signature_request" not in document
            and isinstance(error.get("error_name"), str)
            and bool(error["error_name"])
            and isinstance(error.get("error_msg"), str)
            and bool(error["error_msg"])
        )
    except ValueError:
        return False


def _send_payload(
    input: SendSignatureRequestInput | SendSignatureRequestWithTemplateInput,
    uses_template: bool,
) -> dict[str, Any]:
    payload = {
        "signers": [
            {
                "email_address": signer.email_address,
                "name": signer.name,
                **({"role": signer.role} if uses_template else {}),
            }
            for signer in input.signers
        ],
    }
    return {
        **payload,
        **{
            key: value
            for key, value in (
                ("title", input.title),
                ("subject", input.subject),
                ("message", input.message),
                ("test_mode", input.test_mode),
            )
            if value
        },
    }


def _valid_message(title: str, subject: str, message: str) -> bool:
    return _text_within(title, 255) and _text_within(subject, 255) and _text_within(message, 5000)


def _valid_signer_name(name: str) -> bool:
    return (
        bool(name)
        and _text_within(name, 256)
        and name.strip() == name
        and not any(unicodedata.category(char) == "Cc" for char in name)
    )


def _valid_signers(signers: tuple[SignatureRequestSigner, ...], uses_template: bool) -> bool:
    return 1 <= len(signers) <= 20 and all(
        _valid_email(signer.email_address)
        and _valid_signer_name(signer.name)
        and (_valid_signer_name(signer.role) if uses_template else not signer.role)
        for signer in signers
    )


def _valid_email(email: str) -> bool:
    return _text_within(email, 320) and email.count("@") == 1 and not any(char in email for char in " \r\n")


def _text_within(value: str, size: int) -> bool:
    try:
        return len(value.encode("utf-8")) <= size and "\x00" not in value
    except UnicodeEncodeError:
        return False


def _public_document_url(value: str) -> bool:
    if any(ord(char) < 32 for char in value):
        return False
    try:
        address = urlsplit(value)
        host = address.hostname or ""
        if (
            address.scheme != "https"
            or address.username is not None
            or address.port is not None
            or address.query
            or address.fragment
            or "." not in host
            or host.endswith((".local", ".internal"))
            or " " in host
        ):
            return False
    except ValueError:
        return False
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return True
    return False


def _signature_page(document: Any) -> SignatureRequestPage:
    entries, page, total_pages = _page(document, "signature_requests")
    return SignatureRequestPage(tuple(_status(_document(value)) for value in entries), page, total_pages)


def _templates_page(document: Any) -> TemplatesPage:
    entries, page, total_pages = _page(document, "templates")
    return TemplatesPage(tuple(_template(value) for value in entries), page, total_pages)


def _page(document: Any, key: str) -> tuple[list[Any], int, int]:
    value = _document(document)
    entries = value.get(key)
    metadata = _document(value.get("list_info"))
    page, total_pages = metadata.get("page"), metadata.get("num_pages")
    if total_pages is None:
        total_pages = 0
    if (
        not isinstance(entries, list)
        or type(page) is not int
        or page < 1
        or type(total_pages) is not int
        or total_pages < 0
    ):
        raise ValueError("incomplete Dropbox Sign page")
    return entries, page, total_pages


def _status(document: dict[str, Any], *, validates_id: bool = False) -> SignatureRequestStatus:
    id, title = document.get("signature_request_id"), document.get("title")
    if (
        not isinstance(id, str)
        or not id
        or (validates_id and not _valid_signature_request_id(id))
        or not isinstance(title, str)
        or not title.strip()
        or not all(type(document.get(field)) is bool for field in ("is_complete", "is_declined", "has_error"))
    ):
        raise ValueError("incomplete Dropbox Sign signature request")
    return SignatureRequestStatus(
        id, title, document["is_complete"], document["is_declined"], document["has_error"]
    )


def _template_by_id(document: Any, template_id: str) -> TemplateMetadata:
    output = _template(_document(document).get("template"))
    if output.id != template_id:
        raise ValueError("Dropbox Sign returned an unexpected template")
    return output


def _template(value: Any) -> TemplateMetadata:
    document = _document(value)
    id, title, roles = document.get("template_id"), document.get("title"), document.get("signer_roles")
    if (
        not isinstance(id, str)
        or not _valid_signature_request_id(id)
        or not isinstance(title, str)
        or not title.strip()
        or not isinstance(roles, list)
    ):
        raise ValueError("incomplete Dropbox Sign template")
    names = []
    for role in roles:
        name = _document(role).get("name")
        if not isinstance(name, str) or not _valid_signer_name(name):
            raise ValueError("invalid Dropbox Sign template role")
        names.append(name)
    return TemplateMetadata(id, title, tuple(names))


def _document(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    raise ValueError("Dropbox Sign response is not an object")


def _reject_non_json_number(value: str) -> Any:
    raise ValueError("Dropbox Sign response contains a non-JSON number")


def _json(body: bytes) -> Any:
    return json.loads(body, parse_constant=_reject_non_json_number)


def _temporary_status(status: int) -> bool:
    return status in (408, 429) or status >= 500


def _retry_kind(status: int) -> FailureKind:
    return FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY


def _cause(operation: str, kind: FailureKind) -> Failure:
    return Failure(
        kind, "dropboxsign", operation, f"Dropbox Sign {operation}: {kind.value.lower().replace('_', ' ')}"
    )


def _query_branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _cause(operation, kind))


def _mutation_branch(
    operation: str, branch: str, empty: Output, kind: FailureKind
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _cause(operation, kind))


def _retry_action(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_cause(operation, kind), delay)


def _uncertain(operation: str) -> MutationAttempt[SignatureRequestStatus]:
    return MutationAttempt.uncertain(
        SignatureRequestStatus(),
        _cause(operation, FailureKind.AVAILABILITY),
        Receipt(),
    )
