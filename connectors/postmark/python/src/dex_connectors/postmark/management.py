# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Postmark transactional sends, templates, bounces, suppressions, and inbound activity."""

from __future__ import annotations

import json
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime
from email.errors import HeaderParseError, NonASCIILocalPartDefect
from email.headerregistry import AddressHeader, HeaderRegistry
from functools import partial
from typing import Any, TypeVar
from urllib.parse import quote, urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    MAX_ERROR_BODY_BYTES,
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
from .client import Client, _branch, _failure, _field, _retry_after_seconds, _string
from .models import (
    ActivateBounceInput,
    Bounce,
    BouncePage,
    CreateSuppressionInput,
    CreateTemplateInput,
    DeletedTemplate,
    DeleteSuppressionInput,
    DeleteTemplateInput,
    GetBounceInput,
    GetInboundMessageDetailsInput,
    GetTemplateInput,
    InboundMessage,
    InboundMessageAction,
    InboundMessageActionInput,
    InboundMessagePage,
    ListBouncesInput,
    ListInboundMessagesInput,
    ListSuppressionsInput,
    ListTemplatesInput,
    SendEmailInput,
    SendEmailWithTemplateInput,
    SentEmail,
    Suppression,
    SuppressionAction,
    SuppressionPage,
    Template,
    TemplatePage,
    UpdateTemplateInput,
)

_Output = TypeVar("_Output")
_JSON = dict[str, Any]
_REFUSAL_STATUSES = (400, 401, 403, 404, 411, 413, 414, 415, 422)
_ALIAS = re.compile(r"[A-Za-z][A-Za-z0-9._-]*")
_INBOUND_STATUSES = ("", "blocked", "processed", "queued", "failed", "scheduled")
_EMAIL_HEADERS = HeaderRegistry()


@dataclass(frozen=True, slots=True)
class _Response:
    status: int
    headers: httpx.Headers
    retry_after: float
    body: bytes = b""
    error: str = ""


@dataclass(frozen=True, slots=True)
class _Write:
    method: str
    path: str
    branch: str
    body: _JSON | bytes | None


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Postmark client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated Postmark client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Return the stable Call ID for one logical write."""
        return IdempotencyKey(call_id)


class SendEmailOperation(_Mutation):
    """Send one transactional email with a durable dispatch fence and call-specific read-back marker."""

    _definition = definitions.SEND_EMAIL_DEFINITION

    async def invoke(self, call: Call, input: SendEmailInput) -> MutationAttempt[SentEmail]:
        """Run the operation through the authenticated client."""
        if (
            not _valid_email(input.from_)
            or not _valid_email(input.to)
            or not input.subject.strip()
            or not input.text_body.strip()
        ):
            return _mut_branch(call, "defect", SentEmail(), FailureKind.VALIDATION)
        marker = str(call.idempotency_key or "")
        document = {
            "From": input.from_,
            "To": input.to,
            "Subject": input.subject,
            "TextBody": input.text_body,
            "Metadata": {"dex_call_id": marker},
        }
        return await _limited_write(
            self.client,
            call,
            self._definition,
            _Write("POST", "/email", "sent", document),
            SentEmail(),
            partial(_find_sent_email, self.client, call, marker, input.to, input.subject),
            _sent_email,
        )


class ListTemplatesOperation(_Query):
    """ListTemplates through the Postmark server-token Templates API."""

    _definition = definitions.LIST_TEMPLATES_DEFINITION

    async def invoke(self, call: Call, input: ListTemplatesInput) -> QueryAttempt[TemplatePage]:
        """Run the operation through the authenticated client."""
        path = _page_path("/templates", input.count, input.offset, bounded=False)
        return await _query(self.client, call, path, TemplatePage(), "listed", _template_page)


class GetTemplateOperation(_Query):
    """GetTemplate through the Postmark server-token Templates API."""

    _definition = definitions.GET_TEMPLATE_DEFINITION

    async def invoke(self, call: Call, input: GetTemplateInput) -> QueryAttempt[Template]:
        """Run the operation through the authenticated client."""
        path = (
            "/templates/" + _path(input.template_id_or_alias) if input.template_id_or_alias.strip() else None
        )
        return await _query(self.client, call, path, Template(), "found", partial(_template, require_id=True))


class CreateTemplateOperation(_Mutation):
    """CreateTemplate through the Postmark server-token Templates API."""

    _definition = definitions.CREATE_TEMPLATE_DEFINITION

    async def invoke(self, call: Call, input: CreateTemplateInput) -> MutationAttempt[Template]:
        """Run the operation through the authenticated client."""
        alias = "dex-" + str(call.idempotency_key or "")
        document = _template_document(input, alias)
        if document is None:
            return _mut_branch(call, "defect", Template(), FailureKind.VALIDATION)

        def parse(record: _JSON) -> tuple[Template, str]:
            template = _template(record, require_id=True)
            if template.alias != alias:
                raise ValueError("Postmark template alias did not match")
            return template, str(template.template_id)

        return await _limited_write(
            self.client,
            call,
            self._definition,
            _Write("POST", "/templates", "created", document),
            Template(),
            partial(_find_created_template, self.client, call, alias, input),
            parse,
        )


class UpdateTemplateOperation(_Mutation):
    """UpdateTemplate through the Postmark server-token Templates API."""

    _definition = definitions.UPDATE_TEMPLATE_DEFINITION

    async def invoke(self, call: Call, input: UpdateTemplateInput) -> MutationAttempt[Template]:
        """Run the operation through the authenticated client."""
        document = _template_document(input, input.alias)
        if (
            document is None
            or not input.template_id_or_alias.strip()
            or input.alias
            and not _ALIAS.fullmatch(input.alias)
        ):
            return _mut_branch(call, "defect", Template(), FailureKind.VALIDATION)
        write = _Write("PUT", "/templates/" + _path(input.template_id_or_alias), "updated", document)
        return await _safe_write(self.client, call, write, Template(), partial(_template, require_id=True))


class DeleteTemplateOperation(_Mutation):
    """DeleteTemplate through the Postmark server-token Templates API."""

    _definition = definitions.DELETE_TEMPLATE_DEFINITION

    async def invoke(self, call: Call, input: DeleteTemplateInput) -> MutationAttempt[DeletedTemplate]:
        """Run the operation through the authenticated client."""
        if not input.template_id_or_alias.strip():
            return _mut_branch(call, "defect", DeletedTemplate(), FailureKind.VALIDATION)
        return await _delete_template(self.client, call, input.template_id_or_alias)


class ListBouncesOperation(_Query):
    """ListBounces through the Postmark server-token Bounce API."""

    _definition = definitions.LIST_BOUNCES_DEFINITION

    async def invoke(self, call: Call, input: ListBouncesInput) -> QueryAttempt[BouncePage]:
        """Run the operation through the authenticated client."""
        path = _page_path("/bounces", input.count, input.offset, bounded=True)
        return await _query(self.client, call, path, BouncePage(), "listed", _bounce_page)


class GetBounceOperation(_Query):
    """GetBounce through the Postmark server-token Bounce API."""

    _definition = definitions.GET_BOUNCE_DEFINITION

    async def invoke(self, call: Call, input: GetBounceInput) -> QueryAttempt[Bounce]:
        """Run the operation through the authenticated client."""
        path = f"/bounces/{input.bounce_id}" if _positive_id(input.bounce_id) else None
        return await _query(self.client, call, path, Bounce(), "found", partial(_bounce, require_id=True))


class ActivateBounceOperation(_Mutation):
    """ActivateBounce through the Postmark server-token Bounce API."""

    _definition = definitions.ACTIVATE_BOUNCE_DEFINITION

    async def invoke(self, call: Call, input: ActivateBounceInput) -> MutationAttempt[Bounce]:
        """Run the operation through the authenticated client."""
        if not _positive_id(input.bounce_id):
            return _mut_branch(call, "defect", Bounce(), FailureKind.VALIDATION)
        write = _Write("PUT", f"/bounces/{input.bounce_id}/activate", "activated", b"")
        return await _safe_write(
            self.client,
            call,
            write,
            Bounce(),
            lambda record: _bounce(_field(record, "Bounce"), require_id=True),
        )


class ListSuppressionsOperation(_Query):
    """ListSuppressions through the Postmark server-token Suppressions API."""

    _definition = definitions.LIST_SUPPRESSIONS_DEFINITION

    async def invoke(self, call: Call, input: ListSuppressionsInput) -> QueryAttempt[SuppressionPage]:
        """Run the operation through the authenticated client."""
        path = None
        if _valid_stream(input.stream_id) and (not input.email_address or _valid_email(input.email_address)):
            path = f"/message-streams/{_path(input.stream_id)}/suppressions/dump"
            if input.email_address:
                path += "?" + urlencode({"EmailAddress": input.email_address})
        return await _query(self.client, call, path, SuppressionPage(), "listed", _suppression_page)


class CreateSuppressionOperation(_Mutation):
    """CreateSuppression through the Postmark server-token Suppressions API."""

    _definition = definitions.CREATE_SUPPRESSION_DEFINITION

    async def invoke(self, call: Call, input: CreateSuppressionInput) -> MutationAttempt[SuppressionAction]:
        """Run the operation through the authenticated client."""
        return await _change_suppression(self.client, call, input.stream_id, input.email_address, False)


class DeleteSuppressionOperation(_Mutation):
    """DeleteSuppression through the Postmark server-token Suppressions API."""

    _definition = definitions.DELETE_SUPPRESSION_DEFINITION

    async def invoke(self, call: Call, input: DeleteSuppressionInput) -> MutationAttempt[SuppressionAction]:
        """Run the operation through the authenticated client."""
        return await _change_suppression(self.client, call, input.stream_id, input.email_address, True)


class SendEmailWithTemplateOperation(_Mutation):
    """Send one transactional email using a Postmark template alias and model."""

    _definition = definitions.SEND_EMAIL_WITH_TEMPLATE_DEFINITION

    async def invoke(self, call: Call, input: SendEmailWithTemplateInput) -> MutationAttempt[SentEmail]:
        """Run the operation through the authenticated client."""
        if (
            not _valid_email(input.from_)
            or not _valid_email(input.to)
            or not input.template_alias.strip()
            or not input.template_model
        ):
            return _mut_branch(call, "defect", SentEmail(), FailureKind.VALIDATION)
        marker = str(call.idempotency_key or "")
        document = {
            "From": input.from_,
            "To": input.to,
            "TemplateAlias": input.template_alias,
            "TemplateModel": input.template_model,
            "Metadata": {"dex_call_id": marker},
        }
        return await _limited_write(
            self.client,
            call,
            self._definition,
            _Write("POST", "/email/withTemplate", "sent", document),
            SentEmail(),
            partial(_find_sent_email, self.client, call, marker, input.to, None),
            _sent_email,
        )


class ListInboundMessagesOperation(_Query):
    """ListInboundMessages through the Postmark server-token Messages API."""

    _definition = definitions.LIST_INBOUND_MESSAGES_DEFINITION

    async def invoke(self, call: Call, input: ListInboundMessagesInput) -> QueryAttempt[InboundMessagePage]:
        """Run the operation through the authenticated client."""
        path = (
            _page_path("/messages/inbound", input.count, input.offset, bounded=True, status=input.status)
            if input.status in _INBOUND_STATUSES
            else None
        )
        return await _query(self.client, call, path, InboundMessagePage(), "listed", _inbound_page)


class GetInboundMessageDetailsOperation(_Query):
    """GetInboundMessageDetails through the Postmark server-token Messages API."""

    _definition = definitions.GET_INBOUND_MESSAGE_DETAILS_DEFINITION

    async def invoke(self, call: Call, input: GetInboundMessageDetailsInput) -> QueryAttempt[InboundMessage]:
        """Run the operation through the authenticated client."""
        path = f"/messages/inbound/{_path(input.message_id)}/details" if input.message_id.strip() else None
        return await _query(
            self.client,
            call,
            path,
            InboundMessage(),
            "found",
            partial(_inbound, require_id=True),
            message_lookup=True,
        )


class BypassInboundMessageOperation(_Mutation):
    """BypassInboundMessage through the Postmark server-token Messages API."""

    _definition = definitions.BYPASS_INBOUND_MESSAGE_DEFINITION

    async def invoke(
        self, call: Call, input: InboundMessageActionInput
    ) -> MutationAttempt[InboundMessageAction]:
        """Run the operation through the authenticated client."""
        return await _change_inbound(
            self.client, call, self._definition, input.message_id, "bypass", "Blocked", "bypassed"
        )


class RetryInboundMessageOperation(_Mutation):
    """RetryInboundMessage through the Postmark server-token Messages API."""

    _definition = definitions.RETRY_INBOUND_MESSAGE_DEFINITION

    async def invoke(
        self, call: Call, input: InboundMessageActionInput
    ) -> MutationAttempt[InboundMessageAction]:
        """Run the operation through the authenticated client."""
        return await _change_inbound(
            self.client, call, self._definition, input.message_id, "retry", "Failed", "retried"
        )


def _object(value: object) -> _JSON:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("Postmark returned an invalid object")
    return value


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("Postmark returned an invalid integer")
    return value


def _boolean(value: object) -> bool:
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValueError("Postmark returned an invalid boolean")
    return value


def _items(value: _JSON, field: str) -> list[Any]:
    items = _field(value, field)
    if not isinstance(items, list):
        raise ValueError("Postmark list is missing")
    return items


def _template(value: object, *, require_id: bool = False) -> Template:
    record = _object(value)
    template_id = _integer(_field(record, "TemplateId"))
    if require_id and template_id <= 0:
        raise ValueError("Postmark template ID is missing")
    return Template(
        template_id,
        _string(record, "Name"),
        _string(record, "Alias"),
        _boolean(_field(record, "Active")),
        _string(record, "Subject"),
        _string(record, "TextBody"),
        _string(record, "HtmlBody"),
    )


def _bounce(value: object, *, require_id: bool = False) -> Bounce:
    record = _object(value)
    bounce_id = _integer(_field(record, "ID"))
    if require_id and bounce_id <= 0:
        raise ValueError("Postmark bounce ID is missing")
    return Bounce(
        bounce_id,
        _string(record, "Type"),
        _string(record, "Email"),
        _boolean(_field(record, "Inactive")),
        _boolean(_field(record, "CanActivate")),
        _string(record, "MessageID"),
    )


def _inbound(value: object, *, require_id: bool = False) -> InboundMessage:
    record = _object(value)
    identifier = _string(record, "MessageID")
    if require_id and not identifier:
        raise ValueError("Postmark inbound message ID is missing")
    return InboundMessage(
        identifier,
        _string(record, "From"),
        _string(record, "To"),
        _string(record, "Subject"),
        _string(record, "Status"),
        _string(record, "BlockedReason"),
    )


def _suppression(value: object) -> Suppression:
    record = _object(value)
    return Suppression(
        _string(record, "EmailAddress"),
        _string(record, "SuppressionReason"),
        _string(record, "Origin"),
        _string(record, "CreatedAt"),
    )


def _sent_email(record: _JSON) -> tuple[SentEmail, str]:
    value = SentEmail(_string(record, "MessageID"), _string(record, "To"))
    if not value.message_id:
        raise ValueError("Postmark sent message ID is missing")
    return value, value.message_id


def _path(value: str) -> str:
    return quote(value, safe="$&+:=@")


def _page_path(path: str, count: int, offset: int, *, bounded: bool, status: str = "") -> str | None:
    try:
        count, offset = _integer(count) or 50, _integer(offset)
    except ValueError:
        return None
    if not 1 <= count <= 500 or offset < 0 or (bounded and count + offset > 10_000):
        return None
    query = {"count": str(count), "offset": str(offset)}
    if status:
        query["status"] = status
    return path + "?" + urlencode(query)


def _positive_id(value: int) -> bool:
    return type(value) is int and 0 < value < 1 << 63


def _valid_email(value: str) -> bool:
    if not isinstance(value, str) or "@" not in value or any(char in value for char in '"\r\n'):
        return False
    try:
        header = _EMAIL_HEADERS("to", value)
    except (ValueError, HeaderParseError):
        return False
    return (
        isinstance(header, AddressHeader)
        and len(header.addresses) == 1
        and header.addresses[0].addr_spec == value
        and all(isinstance(defect, NonASCIILocalPartDefect) for defect in header.defects)
    )


def _valid_stream(stream_id: str) -> bool:
    return bool(stream_id) and stream_id.strip() == stream_id and "/" not in stream_id


def _template_document(
    input: CreateTemplateInput | UpdateTemplateInput,
    alias: str = "",
) -> _JSON | None:
    if (
        not input.name.strip()
        or not input.subject.strip()
        or not (input.text_body.strip() or input.html_body.strip())
    ):
        return None
    document = {
        "Name": input.name,
        "Subject": input.subject,
        "TextBody": input.text_body,
        "HtmlBody": input.html_body,
    }
    if alias:
        document["Alias"] = alias
    return document


def _op(call: Call) -> str:
    return call.operation.operation_id


def _mut_branch(call: Call, branch: str, empty: _Output, kind: FailureKind) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(
        branch, empty, Receipt(), _failure(_op(call), kind, "Postmark operation could not be completed")
    )


def _retry(call: Call, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(_op(call), kind, "Postmark operation may be retried"), delay)


async def _query(
    client: Client,
    call: Call,
    path: str | None,
    empty: _Output,
    branch: str,
    parse: Callable[[_JSON], _Output],
    *,
    message_lookup: bool = False,
) -> QueryAttempt[_Output]:
    if path is None:
        return _branch(_op(call), "defect", empty, FailureKind.VALIDATION, "Postmark input is invalid")
    return await client._run_query(
        call, _op(call), path, empty, branch, parse, is_message_lookup=message_lookup
    )


def _encode(value: _JSON | bytes | None) -> bytes | None:
    if value is None or isinstance(value, bytes):
        return value
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()


async def _send(client: Client, request: httpx.Request) -> httpx.Response:
    response, _ = await send_traced(client.http_client, request)
    return response


async def _consume(client: Client, response: httpx.Response) -> _Response:
    try:
        limit = MAX_ERROR_BODY_BYTES if response.status_code == 409 else client.max_response_bytes
        retry_after = _retry_after_seconds(response)
        try:
            body = await read_bounded_body(response, limit)
            return _Response(response.status_code, response.headers, retry_after, body)
        except BodyTooLargeError:
            return _Response(response.status_code, response.headers, retry_after, error="too_large")
        except ProviderTransportError:
            return _Response(response.status_code, response.headers, retry_after, error="interrupted")
    finally:
        await response.aclose()


def _document(result: _Response) -> _JSON:
    if result.error:
        raise ValueError("Postmark response body is unavailable")
    return _object(json.loads(result.body))


def _definite_refusal(result: _Response) -> bool:
    if result.status not in _REFUSAL_STATUSES:
        return False
    try:
        record = _document(result)
        return _integer(_field(record, "ErrorCode")) != 0 and bool(_string(record, "Message").strip())
    except ValueError:
        return False


async def _safe_write(
    client: Client,
    call: Call,
    write: _Write,
    empty: _Output,
    parse: Callable[[_JSON], _Output],
    *,
    suppressions: bool = False,
) -> MutationAttempt[_Output]:
    try:
        payload = _encode(write.body)
    except (TypeError, ValueError):
        return _mut_branch(call, "defect", empty, FailureKind.LOCAL_DEFECT)
    request = await client._prepare_request(call, write.method, write.path, payload)
    if request is None:
        return _mut_branch(call, "defect", empty, FailureKind.AUTHENTICATION)
    try:
        result = await _consume(client, await _send(client, request))
    except ProviderTransportError:
        return _retry(call, FailureKind.AVAILABILITY)
    if result.status == 429:
        return _retry(call, FailureKind.RATE_LIMIT, result.retry_after)
    if result.status == 408 or result.status >= 500:
        return _retry(call, FailureKind.AVAILABILITY, 0 if suppressions else result.retry_after)
    if result.status == 409 and not suppressions:
        try:
            duplicate = _document(result).get("name") == "invalid_idempotent_request"
        except ValueError:
            duplicate = False
        if duplicate:
            return _mut_branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        return _retry(call, FailureKind.AVAILABILITY)
    if result.status not in ((200,) if suppressions else (200, 201, 202)):
        if _definite_refusal(result):
            return _mut_branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        return _retry(call, FailureKind.TRANSPORT)
    if result.error == "too_large":
        return _retry(call, FailureKind.RESPONSE_TOO_LARGE)
    if result.error:
        return _retry(call, FailureKind.AVAILABILITY)
    try:
        value = parse(_document(result))
    except ValueError:
        return _retry(call, FailureKind.PROTOCOL)
    if isinstance(value, SuppressionAction) and value.status == "Failed":
        return _mut_branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    return MutationAttempt.branch_result(write.branch, value, Receipt())


async def _delete_template(client: Client, call: Call, name: str) -> MutationAttempt[DeletedTemplate]:
    empty = DeletedTemplate()
    request = await client._prepare_request(call, "DELETE", "/templates/" + _path(name))
    if request is None:
        return _mut_branch(call, "defect", empty, FailureKind.AUTHENTICATION)
    try:
        result = await _consume(client, await _send(client, request))
    except ProviderTransportError:
        return _retry(call, FailureKind.AVAILABILITY)
    if result.status == 429:
        return _retry(call, FailureKind.RATE_LIMIT, result.retry_after)
    if result.status == 408 or result.status >= 500:
        return _retry(call, FailureKind.AVAILABILITY)
    if _template_missing(result):
        return MutationAttempt.branch_result("deleted", DeletedTemplate(True), Receipt())
    if result.status != 200:
        return _mut_branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if result.error:
        return _retry(call, FailureKind.AVAILABILITY)
    try:
        if _integer(_field(_document(result), "ErrorCode")) == 0:
            return MutationAttempt.branch_result("deleted", DeletedTemplate(True), Receipt())
    except ValueError:
        pass
    return _mut_branch(call, "defect", empty, FailureKind.PROTOCOL)


async def _limited_write(
    client: Client,
    call: Call,
    definition: MutationDefinition,
    write: _Write,
    empty: _Output,
    read_back: Callable[[], Awaitable[_Output | None]],
    parse: Callable[[_JSON], tuple[_Output, str]],
) -> MutationAttempt[_Output]:
    def uncertain(kind: FailureKind) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(
            empty, _failure(_op(call), kind, "Postmark write could not be confirmed"), Receipt()
        )

    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mut_branch(call, "defect", empty, FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(call, FailureKind.AVAILABILITY)
    if decision.kind != DecisionKind.SEND_ALLOWED:
        try:
            confirmed = await read_back()
        except (ValueError, ProviderTransportError):
            return _retry(call, FailureKind.AVAILABILITY)
        if confirmed is not None:
            return MutationAttempt.branch_result(write.branch, confirmed, Receipt())
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return uncertain(FailureKind.TRANSPORT)
    try:
        payload = _encode(write.body)
    except (TypeError, ValueError):
        return _mut_branch(call, "defect", empty, FailureKind.LOCAL_DEFECT)
    request = await client._prepare_request(call, write.method, write.path, payload)
    prior_sends = decision.prior_send_upper_bound
    if request is None:
        if prior_sends:
            return uncertain(FailureKind.AUTHENTICATION)
        return _mut_branch(call, "defect", empty, FailureKind.AUTHENTICATION)

    async def dispatch(_: datetime) -> httpx.Response:
        return await _send(client, request)

    try:
        result = await _consume(client, await fence.dispatch(dispatch))
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _retry(call, FailureKind.AVAILABILITY)
    except (ProviderTransportError, TimeoutError):
        return _retry(call, FailureKind.TRANSPORT)
    try:
        if result.status in (429, 503):
            await fence.record_can_resend()
            kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
            return _retry(call, kind, result.retry_after)
        if result.status == 408 or result.status >= 500:
            return _retry(call, FailureKind.AVAILABILITY)
        if result.status != 200:
            if not _definite_refusal(result):
                return _retry(call, FailureKind.TRANSPORT)
            await fence.record_can_resend()
            if not prior_sends:
                return _mut_branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
            if prior_sends >= call.max_sends:
                return uncertain(FailureKind.PROVIDER_REJECTION)
            return _retry(call, FailureKind.TRANSPORT)
        if result.error:
            return _retry(call, FailureKind.TRANSPORT)
        try:
            value, provider_id = parse(_document(result))
        except ValueError:
            return _retry(call, FailureKind.PROTOCOL)
        await fence.record_provider_id(provider_id)
        return MutationAttempt.branch_result(write.branch, value, Receipt())
    except (CheckpointError, DispatchNotAllowedError):
        return _retry(call, FailureKind.AVAILABILITY)


async def _lookup(client: Client, call: Call, path: str) -> _Response:
    request = await client._prepare_request(call, "GET", path)
    if request is None:
        raise ValueError("Postmark credentials are unavailable")
    return await _consume(client, await _send(client, request))


def _template_missing(result: _Response) -> bool:
    return result.status == 404 or (
        result.status == 422 and result.headers.get("X-PM-ApiErrorCode") == "1101"
    )


async def _find_created_template(
    client: Client,
    call: Call,
    alias: str,
    input: CreateTemplateInput,
) -> Template | None:
    result = await _lookup(client, call, "/templates/" + _path(alias))
    if _template_missing(result):
        return None
    if result.status != 200:
        raise ValueError("Postmark template lookup failed")
    template = _template(_document(result), require_id=True)
    if (template.alias, template.name, template.subject, template.text_body, template.html_body) != (
        alias,
        input.name,
        input.subject,
        input.text_body,
        input.html_body,
    ):
        raise ValueError("Postmark template does not match the call")
    return template


async def _find_sent_email(
    client: Client,
    call: Call,
    marker: str,
    recipient: str,
    subject: str | None,
) -> SentEmail | None:
    query = urlencode({"count": "50", "metadata_dex_call_id": marker, "offset": "0"})
    result = await _lookup(client, call, "/messages/outbound?" + query)
    if result.status != 200:
        raise ValueError("Postmark outbound lookup failed")
    messages = []
    for item in _items(_document(result), "Messages"):
        record = _object(item)
        to = _field(record, "To")
        recipients = (
            [] if to is None else [_string(_object(entry), "Email") for entry in _items(record, "To")]
        )
        messages.append((_string(record, "MessageID"), _string(record, "Subject"), recipients))
    for message_id, message_subject, recipients in messages:
        if message_id and (subject is None or message_subject == subject) and recipient in recipients:
            return SentEmail(message_id, recipient)
    return None


async def _confirm_inbound_action(
    client: Client,
    call: Call,
    path: str,
    message_id: str,
    previous_status: str,
) -> InboundMessageAction | None:
    result = await _lookup(client, call, path + "/details")
    if result.status != 200:
        raise ValueError("Postmark inbound lookup failed")
    message = _inbound(_document(result), require_id=True)
    if (
        message.message_id == message_id
        and message.status
        and message.status.casefold() != previous_status.casefold()
    ):
        return InboundMessageAction(message_id, True)
    return None


async def _change_inbound(
    client: Client,
    call: Call,
    definition: MutationDefinition,
    message_id: str,
    action: str,
    previous_status: str,
    branch: str,
) -> MutationAttempt[InboundMessageAction]:
    empty = InboundMessageAction()
    if not message_id.strip():
        return _mut_branch(call, "defect", empty, FailureKind.VALIDATION)
    path = "/messages/inbound/" + _path(message_id)

    def accept(record: _JSON) -> tuple[InboundMessageAction, str]:
        if _integer(_field(record, "ErrorCode")) != 0 or not _string(record, "Message"):
            raise ValueError("Postmark did not confirm inbound action")
        return InboundMessageAction(message_id, True), message_id

    return await _limited_write(
        client,
        call,
        definition,
        _Write("PUT", path + "/" + action, branch, b""),
        empty,
        partial(_confirm_inbound_action, client, call, path, message_id, previous_status),
        accept,
    )


async def _change_suppression(
    client: Client,
    call: Call,
    stream: str,
    email: str,
    delete: bool,
) -> MutationAttempt[SuppressionAction]:
    empty = SuppressionAction()
    if not _valid_stream(stream) or not _valid_email(email):
        return _mut_branch(call, "defect", empty, FailureKind.VALIDATION)
    path = "/message-streams/" + _path(stream) + "/suppressions"
    branch = "deleted" if delete else "suppressed"
    if delete:
        path += "/delete"

    def parse(record: _JSON) -> SuppressionAction:
        entries = _items(record, "Suppressions")
        if len(entries) != 1:
            raise ValueError("Postmark suppression response has an invalid item count")
        entry = _object(entries[0])
        address, status = _string(entry, "EmailAddress"), _string(entry, "Status")
        if address != email or status not in ("Deleted" if delete else "Suppressed", "Failed"):
            raise ValueError("Postmark suppression response does not match the input")
        return SuppressionAction(address, status)

    write = _Write("POST", path, branch, {"Suppressions": [{"EmailAddress": email}]})
    return await _safe_write(client, call, write, empty, parse, suppressions=True)


def _template_page(record: _JSON) -> TemplatePage:
    return TemplatePage(
        _integer(_field(record, "TotalCount")), tuple(_template(item) for item in _items(record, "Templates"))
    )


def _bounce_page(record: _JSON) -> BouncePage:
    return BouncePage(
        _integer(_field(record, "TotalCount")), tuple(_bounce(item) for item in _items(record, "Bounces"))
    )


def _suppression_page(record: _JSON) -> SuppressionPage:
    return SuppressionPage(tuple(_suppression(item) for item in _items(record, "Suppressions")))


def _inbound_page(record: _JSON) -> InboundMessagePage:
    return InboundMessagePage(
        _integer(_field(record, "TotalCount")),
        tuple(_inbound(item) for item in _items(record, "InboundMessages")),
    )
