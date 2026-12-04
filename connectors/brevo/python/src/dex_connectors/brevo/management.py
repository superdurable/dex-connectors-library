# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Brevo contact, attribute, sender, and transactional email operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any, TypeVar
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
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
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

from ._generated import definitions
from .client import (
    Client,
    _definite_refusal,
    _email_path,
    _encode_payload,
    _failure,
    _is_retry_status,
    _rejection_kind,
    _retry_after_seconds,
    is_plain_email,
)
from .models import (
    AttributeChangeResult,
    AttributeEnumerationValue,
    AttributeIdentity,
    AttributesList,
    ContactChangeResult,
    ContactIdentity,
    ContactsList,
    ContactWriteResult,
    CreateAttributeInput,
    CreateContactInput,
    CreateSenderInput,
    DeleteAttributeInput,
    DeleteContactInput,
    DeleteSenderInput,
    EmailSendResult,
    ListAttributesInput,
    ListContactsInput,
    ListSendersInput,
    SendEmailInput,
    SenderChangeResult,
    SenderIdentity,
    SendersList,
    SendTemplateEmailInput,
    UpdateAttributeInput,
    UpdateContactInput,
    UpdateSenderInput,
)

_Output = TypeVar("_Output")
_JSON = dict[str, Any]
_ATTRIBUTE_CATEGORIES = ("normal", "transactional", "category", "calculated", "global")
_ATTRIBUTE_NAME = re.compile(r"[A-Z0-9_]{1,100}")


@dataclass(frozen=True, slots=True)
class _Response:
    status: int
    retry_after: float
    body: bytes = b""
    body_error: str = ""


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Brevo client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Brevo client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Return the stable Call ID for the logical mutation."""
        return IdempotencyKey(call_id)


class CreateContactOperation(_Mutation):
    """Create a contact by email without updating an existing contact."""

    _definition = definitions.CREATE_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: CreateContactInput) -> MutationAttempt[ContactWriteResult]:
        """Run the operation through the authenticated client."""
        empty = ContactWriteResult()
        if not is_plain_email(input.email) or not _attributes(input.attributes):
            return _defect(call, empty)
        document: _JSON = {"email": input.email, "updateEnabled": False}
        if input.attributes:
            document["attributes"] = input.attributes

        def parse(result: _Response) -> ContactWriteResult:
            return ContactWriteResult(
                id=_id(_created_object(result).get("id")), email=input.email, created=True
            )

        return await _limited_create(
            self.client, call, self._definition, "/contacts", document, empty, "created", parse
        )


class ListContactsOperation(_Query):
    """List one page of contact IDs and emails."""

    _definition = definitions.LIST_CONTACTS_DEFINITION

    async def invoke(self, call: Call, input: ListContactsInput) -> QueryAttempt[ContactsList]:
        """Run the operation through the authenticated client."""
        try:
            limit, offset = _integer(input.limit), _integer(input.offset)
            path = (
                "/contacts?" + urlencode({"limit": limit or 50, "offset": offset})
                if 0 <= limit <= 1000 and offset >= 0
                else None
            )
        except ValueError:
            path = None
        return await _query(self.client, call, path, ContactsList(), _contact_list)


class UpdateContactOperation(_Mutation):
    """Set absolute attributes on a contact identified by email."""

    _definition = definitions.UPDATE_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: UpdateContactInput) -> MutationAttempt[ContactChangeResult]:
        """Run the operation through the authenticated client."""
        empty = ContactChangeResult()
        if not is_plain_email(input.email) or not input.attributes or not _attributes(input.attributes):
            return _defect(call, empty)
        return await _no_content(
            self.client,
            call,
            "PUT",
            "/contacts/" + _email_path(input.email),
            {"attributes": input.attributes},
            ContactChangeResult(input.email),
            empty,
            "updated",
        )


class DeleteContactOperation(_Mutation):
    """Delete a contact identified by email."""

    _definition = definitions.DELETE_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: DeleteContactInput) -> MutationAttempt[ContactChangeResult]:
        """Run the operation through the authenticated client."""
        empty = ContactChangeResult()
        if not is_plain_email(input.email):
            return _defect(call, empty)
        return await _no_content(
            self.client,
            call,
            "DELETE",
            "/contacts/" + _email_path(input.email),
            None,
            ContactChangeResult(input.email),
            empty,
            "deleted",
        )


class ListAttributesOperation(_Query):
    """List contact attribute names, categories, and types."""

    _definition = definitions.LIST_ATTRIBUTES_DEFINITION

    async def invoke(self, call: Call, input: ListAttributesInput) -> QueryAttempt[AttributesList]:
        """Run the operation through the authenticated client."""
        return await _query(self.client, call, "/contacts/attributes", AttributesList(), _attribute_list)


class CreateAttributeOperation(_Mutation):
    """Create a contact attribute with its type, options, or formula."""

    _definition = definitions.CREATE_ATTRIBUTE_DEFINITION

    async def invoke(self, call: Call, input: CreateAttributeInput) -> MutationAttempt[AttributeChangeResult]:
        """Run the operation through the authenticated client."""
        empty = AttributeChangeResult()
        if not _ATTRIBUTE_NAME.fullmatch(input.name) or not _attribute_input(
            input.category, input.options, input.enumeration, input.value, input.type
        ):
            return _defect(call, empty)
        document = _attribute_document(input.options, input.enumeration, input.value, input.type)
        path = f"/contacts/attributes/{input.category}/{input.name}"
        return await _limited_create(
            self.client,
            call,
            self._definition,
            path,
            document,
            empty,
            "created",
            lambda _: AttributeChangeResult(input.category, input.name),
        )


class UpdateAttributeOperation(_Mutation):
    """Replace a contact attribute's choices or formula."""

    _definition = definitions.UPDATE_ATTRIBUTE_DEFINITION

    async def invoke(self, call: Call, input: UpdateAttributeInput) -> MutationAttempt[AttributeChangeResult]:
        """Run the operation through the authenticated client."""
        empty = AttributeChangeResult()
        if not _ATTRIBUTE_NAME.fullmatch(input.name) or not _attribute_input(
            input.category, input.options, input.enumeration, input.value
        ):
            return _defect(call, empty)
        document = _attribute_document(input.options, input.enumeration, input.value)
        path = f"/contacts/attributes/{input.category}/{input.name}"
        return await _no_content(
            self.client,
            call,
            "PUT",
            path,
            document,
            AttributeChangeResult(input.category, input.name),
            empty,
            "updated",
        )


class DeleteAttributeOperation(_Mutation):
    """Delete a contact attribute by category and name."""

    _definition = definitions.DELETE_ATTRIBUTE_DEFINITION

    async def invoke(self, call: Call, input: DeleteAttributeInput) -> MutationAttempt[AttributeChangeResult]:
        """Run the operation through the authenticated client."""
        empty = AttributeChangeResult()
        if input.category not in _ATTRIBUTE_CATEGORIES or not _ATTRIBUTE_NAME.fullmatch(input.name):
            return _defect(call, empty)
        path = f"/contacts/attributes/{input.category}/{input.name}"
        return await _no_content(
            self.client,
            call,
            "DELETE",
            path,
            None,
            AttributeChangeResult(input.category, input.name),
            empty,
            "deleted",
        )


class ListSendersOperation(_Query):
    """List email sender IDs, names, addresses, and active status."""

    _definition = definitions.LIST_SENDERS_DEFINITION

    async def invoke(self, call: Call, input: ListSendersInput) -> QueryAttempt[SendersList]:
        """Run the operation through the authenticated client."""
        return await _query(self.client, call, "/senders", SendersList(), _sender_list)


class CreateSenderOperation(_Mutation):
    """Create an email sender. Brevo sends an address verification message."""

    _definition = definitions.CREATE_SENDER_DEFINITION

    async def invoke(self, call: Call, input: CreateSenderInput) -> MutationAttempt[SenderChangeResult]:
        """Run the operation through the authenticated client."""
        empty = SenderChangeResult()
        if not is_plain_email(input.email) or not input.name.strip():
            return _defect(call, empty)
        return await _limited_create(
            self.client,
            call,
            self._definition,
            "/senders",
            {"email": input.email, "name": input.name},
            empty,
            "created",
            lambda result: SenderChangeResult(_id(_created_object(result).get("id"))),
        )


class UpdateSenderOperation(_Mutation):
    """Set an existing sender's display name."""

    _definition = definitions.UPDATE_SENDER_DEFINITION

    async def invoke(self, call: Call, input: UpdateSenderInput) -> MutationAttempt[SenderChangeResult]:
        """Run the operation through the authenticated client."""
        empty = SenderChangeResult()
        try:
            identifier = _id(input.id)
        except ValueError:
            return _defect(call, empty)
        if not input.name.strip():
            return _defect(call, empty)
        return await _no_content(
            self.client,
            call,
            "PUT",
            f"/senders/{identifier}",
            {"name": input.name},
            SenderChangeResult(identifier),
            empty,
            "updated",
        )


class DeleteSenderOperation(_Mutation):
    """Delete an email sender by numeric ID."""

    _definition = definitions.DELETE_SENDER_DEFINITION

    async def invoke(self, call: Call, input: DeleteSenderInput) -> MutationAttempt[SenderChangeResult]:
        """Run the operation through the authenticated client."""
        empty = SenderChangeResult()
        try:
            identifier = _id(input.id)
        except ValueError:
            return _defect(call, empty)
        return await _no_content(
            self.client,
            call,
            "DELETE",
            f"/senders/{identifier}",
            None,
            SenderChangeResult(identifier),
            empty,
            "deleted",
        )


class SendEmailOperation(_Mutation):
    """Send one transactional email with inline text or HTML content."""

    _definition = definitions.SEND_EMAIL_DEFINITION

    async def invoke(self, call: Call, input: SendEmailInput) -> MutationAttempt[EmailSendResult]:
        """Run the operation through the authenticated client."""
        empty = EmailSendResult()
        if (
            not is_plain_email(input.sender_email)
            or not is_plain_email(input.to_email)
            or not input.sender_name.strip()
            or not input.subject.strip()
            or not (input.text_content or input.html_content)
        ):
            return _defect(call, empty)
        document: _JSON = {
            "sender": {"email": input.sender_email, "name": input.sender_name},
            "to": [{"email": input.to_email}],
            "subject": input.subject,
        }
        if input.text_content:
            document["textContent"] = input.text_content
        if input.html_content:
            document["htmlContent"] = input.html_content
        return await _limited_create(
            self.client,
            call,
            self._definition,
            "/smtp/email",
            document,
            empty,
            "sent",
            lambda result: EmailSendResult(_required_text(_created_object(result).get("messageId"))),
        )


class SendTemplateEmailOperation(_Mutation):
    """Send one transactional email from a configured Brevo template."""

    _definition = definitions.SEND_TEMPLATE_EMAIL_DEFINITION

    async def invoke(self, call: Call, input: SendTemplateEmailInput) -> MutationAttempt[EmailSendResult]:
        """Run the operation through the authenticated client."""
        empty = EmailSendResult()
        try:
            template = _id(input.template_id)
        except ValueError:
            return _defect(call, empty)
        if not is_plain_email(input.to_email) or any(not name.strip() for name in input.params):
            return _defect(call, empty)
        document: _JSON = {"templateId": template, "to": [{"email": input.to_email}]}
        if input.params:
            document["params"] = input.params
        return await _limited_create(
            self.client,
            call,
            self._definition,
            "/smtp/email",
            document,
            empty,
            "sent",
            lambda result: EmailSendResult(_required_text(_created_object(result).get("messageId"))),
        )


def _name(call: Call) -> str:
    return call.operation.operation_id


def _mutation_branch(
    call: Call, branch: str, output: _Output, kind: FailureKind, message: str
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, output, Receipt(), _failure(_name(call), kind, message))


def _defect(call: Call, output: _Output) -> MutationAttempt[_Output]:
    return _mutation_branch(
        call, "defect", output, FailureKind.VALIDATION, "Brevo input is invalid or too large"
    )


async def _send(client: Client, request: httpx.Request) -> httpx.Response:
    response, _ = await send_traced(client.http_client, request)
    return response


async def _consume(client: Client, response: httpx.Response) -> _Response:
    try:
        delay = _retry_after_seconds(response)
        try:
            body = await read_bounded_body(response, client.max_response_bytes)
            return _Response(response.status_code, delay, body)
        except BodyTooLargeError:
            return _Response(response.status_code, delay, body_error="too_large")
        except ProviderTransportError:
            return _Response(response.status_code, delay, body_error="interrupted")
    finally:
        await response.aclose()


async def _query(
    client: Client, call: Call, path: str | None, empty: _Output, parse: Callable[[object], _Output]
) -> QueryAttempt[_Output]:
    operation = _name(call)

    def terminal(branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind, message))

    if path is None:
        return terminal("defect", FailureKind.VALIDATION, "Brevo input is invalid")
    request = await client.build_request(call, operation, "GET", path, None)
    if isinstance(request, Failure):
        return QueryAttempt.branch_result("defect", empty, Receipt(), request)
    try:
        result = await _consume(client, await _send(client, request))
    except ProviderTransportError:
        return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT, "Brevo response is unavailable"))
    if _is_retry_status(result.status):
        kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
        return QueryAttempt.retry(
            _failure(operation, kind, "Brevo asked to retry the read"), result.retry_after
        )
    if result.status != 200:
        return terminal("providerRejected", _rejection_kind(result.status), "Brevo rejected the read")
    if result.body_error == "too_large":
        return terminal(
            "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Brevo response exceeded the limit"
        )
    if result.body_error:
        return QueryAttempt.retry(
            _failure(operation, FailureKind.TRANSPORT, "Brevo response was interrupted")
        )
    try:
        return QueryAttempt.branch_result("listed", parse(json.loads(result.body)), Receipt())
    except ValueError:
        return terminal("invalidResponse", FailureKind.PROTOCOL, "Brevo returned invalid JSON")


async def _no_content(
    client: Client,
    call: Call,
    method: str,
    path: str,
    document: _JSON | None,
    value: _Output,
    empty: _Output,
    branch: str,
) -> MutationAttempt[_Output]:
    operation = _name(call)
    payload = _encode_payload(document) if document is not None else None
    if payload is not None and len(payload) > 1 << 20:
        return _defect(call, empty)
    request = await client.build_request(call, operation, method, path, payload)
    repeated = call.context is not None and call.context.attempt > 1
    if isinstance(request, Failure):
        if repeated:
            return MutationAttempt.retry(
                _failure(operation, FailureKind.TRANSPORT, "An earlier Brevo write remains unconfirmed")
            )
        return MutationAttempt.branch_result("defect", empty, Receipt(), request)
    try:
        result = await _consume(client, await _send(client, request))
    except ProviderTransportError:
        return MutationAttempt.retry(
            _failure(operation, FailureKind.TRANSPORT, "Brevo response is unavailable")
        )
    if _is_retry_status(result.status):
        kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
        return MutationAttempt.retry(
            _failure(operation, kind, "Brevo asked to retry the write"), result.retry_after
        )
    if result.status == 204:
        if result.body_error or result.body:
            return MutationAttempt.retry(
                _failure(operation, FailureKind.PROTOCOL, "Brevo acknowledgment is invalid")
            )
        return MutationAttempt.branch_result(branch, value, Receipt())
    if repeated or result.body_error or not _definite_refusal(result.status, result.body):
        return MutationAttempt.retry(
            _failure(operation, FailureKind.TRANSPORT, "Brevo write outcome is unknown")
        )
    if result.status == 404:
        return _mutation_branch(
            call, "notFound", empty, FailureKind.NOT_FOUND, "Brevo did not find the resource"
        )
    return _mutation_branch(
        call, "providerRejected", empty, _rejection_kind(result.status), "Brevo rejected the write"
    )


async def _limited_create(
    client: Client,
    call: Call,
    definition: MutationDefinition,
    path: str,
    document: _JSON,
    empty: _Output,
    branch: str,
    parse: Callable[[_Response], _Output],
) -> MutationAttempt[_Output]:
    operation = _name(call)
    payload = _encode_payload(document)
    if len(payload) > 1 << 20:
        return _defect(call, empty)

    def retry(kind: FailureKind, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(_failure(operation, kind, "Brevo write may be retried"), delay)

    def uncertain(kind: FailureKind) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(
            empty, _failure(operation, kind, "Brevo write could not be confirmed"), Receipt()
        )

    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_branch(
            call, "defect", empty, FailureKind.LOCAL_DEFECT, "Brevo dispatch fence is invalid"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return retry(FailureKind.TRANSPORT)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return uncertain(FailureKind.TRANSPORT)
    request = await client.build_request(call, operation, "POST", path, payload)
    if isinstance(request, Failure):
        return MutationAttempt.branch_result("defect", empty, Receipt(), request)

    async def dispatch(_: datetime) -> httpx.Response:
        return await _send(client, request)

    at_cap = decision.prior_send_upper_bound + 1 >= call.max_sends
    try:
        result = await _consume(client, await fence.dispatch(dispatch))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return retry(FailureKind.AVAILABILITY)
    except (ProviderTransportError, TimeoutError):
        return uncertain(FailureKind.TRANSPORT) if at_cap else retry(FailureKind.TRANSPORT)
    if result.status in (429, 503):
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return retry(FailureKind.AVAILABILITY)
        return retry(FailureKind.RATE_LIMIT, result.retry_after)
    if _is_retry_status(result.status):
        return uncertain(FailureKind.TRANSPORT) if at_cap else retry(FailureKind.TRANSPORT)
    if result.status != 201:
        if (
            decision.prior_send_upper_bound
            or result.body_error
            or not _definite_refusal(result.status, result.body)
        ):
            return retry(FailureKind.TRANSPORT)
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return retry(FailureKind.TRANSPORT)
        return _mutation_branch(
            call, "providerRejected", empty, _rejection_kind(result.status), "Brevo rejected the write"
        )
    try:
        return MutationAttempt.branch_result(branch, parse(result), Receipt())
    except ValueError:
        return uncertain(FailureKind.PROTOCOL) if at_cap else retry(FailureKind.PROTOCOL)


def _object(value: object) -> _JSON:
    if not isinstance(value, dict):
        raise ValueError("Brevo did not return an object")
    return value


def _items(value: object, field: str) -> list[Any]:
    items = _object(value).get(field)
    if not isinstance(items, list):
        raise ValueError("Brevo did not return the expected list")
    return items


def _text(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Brevo returned invalid text")
    return value


def _required_text(value: object) -> str:
    result = _text(value)
    if not result:
        raise ValueError("Brevo returned missing text")
    return result


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("Brevo returned an invalid integer")
    return value


def _id(value: object) -> int:
    identifier = _integer(value)
    if identifier <= 0:
        raise ValueError("Brevo did not return a positive ID")
    return identifier


def _contact_list(value: object) -> ContactsList:
    count = _integer(_object(value).get("count"))
    if count < 0:
        raise ValueError("Brevo returned an invalid count")
    contacts = []
    for item in _items(value, "contacts"):
        record = _object(item)
        email = _text(record.get("email"))
        if email and not is_plain_email(email):
            raise ValueError("Brevo returned an invalid contact email")
        contacts.append(ContactIdentity(_id(record.get("id")), email))
    return ContactsList(tuple(contacts), count)


def _attribute_list(value: object) -> AttributesList:
    attributes = []
    for item in _items(value, "attributes"):
        record = _object(item)
        attributes.append(
            AttributeIdentity(
                _required_text(record.get("name")),
                _required_text(record.get("category")),
                _required_text(record.get("type")),
            )
        )
    return AttributesList(tuple(attributes))


def _sender_list(value: object) -> SendersList:
    senders = []
    for item in _items(value, "senders"):
        record = _object(item)
        email, active = _text(record.get("email")), record.get("active")
        if not is_plain_email(email) or (active is not None and type(active) is not bool):
            raise ValueError("Brevo returned invalid sender data")
        senders.append(
            SenderIdentity(_id(record.get("id")), _required_text(record.get("name")), email, bool(active))
        )
    return SendersList(tuple(senders))


def _created_object(result: _Response) -> _JSON:
    if result.body_error:
        raise ValueError("Brevo response body could not be read")
    return _object(json.loads(result.body))


def _attributes(attributes: dict[str, str]) -> bool:
    return all(name and name.upper() == name for name in attributes)


def _nonblank_option(value: str) -> bool:
    return bool(value.strip()) and len(value.encode()) <= 200


def _attribute_input(
    category: str,
    options: tuple[str, ...],
    enumeration: tuple[AttributeEnumerationValue, ...],
    value: str,
    attribute_type: str | None = None,
) -> bool:
    if category == "normal":
        if enumeration or value or not all(_nonblank_option(option) for option in options):
            return False
        return (
            bool(options)
            if attribute_type is None
            else bool(attribute_type) and bool(options) == (attribute_type == "multiple-choice")
        )
    if category == "category":
        return (
            attribute_type in (None, "category")
            and not options
            and not value
            and bool(enumeration)
            and all(_nonblank_option(item.label) for item in enumeration)
        )
    if category in ("calculated", "global"):
        return not attribute_type and bool(value.strip()) and not options and not enumeration
    return (
        category == "transactional" and bool(attribute_type) and not value and not options and not enumeration
    )


def _attribute_document(
    options: tuple[str, ...],
    enumeration: tuple[AttributeEnumerationValue, ...],
    value: str,
    attribute_type: str = "",
) -> _JSON:
    document: _JSON = {}
    if options:
        document["multiCategoryOptions"] = options
    if enumeration:
        document["enumeration"] = [{"value": item.value, "label": item.label} for item in enumeration]
    if value:
        document["value"] = value
    if attribute_type:
        document["type"] = attribute_type
    return document
