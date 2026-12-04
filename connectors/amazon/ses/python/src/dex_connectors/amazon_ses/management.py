# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""SES identity, template, and bounded email operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, Generic, TypeVar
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

from ._generated import definitions as contracts
from ._generated import models
from .client import Client, _Exchange, _identity_path_segment

_INPUT = TypeVar("_INPUT")
_OUTPUT = TypeVar("_OUTPUT")
_IDENTITY = re.compile(r"[A-Za-z0-9._+@-]{1,254}")
_NAME = re.compile(r"[A-Za-z0-9_-]{1,64}")
_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+", re.ASCII)
_IDENTITIES = "/v2/email/identities"
_TEMPLATES = "/v2/email/templates"
_CUSTOM_TEMPLATES = "/v2/email/custom-verification-email-templates"
_OUTBOUND = "/v2/email/outbound-emails"
_REFUSALS = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_HTML_ESCAPES = str.maketrans({character: f"\\u{ord(character):04x}" for character in "<>&\u2028\u2029"})


class _Operation(Generic[_INPUT, _OUTPUT]):
    def __init__(self, client: Client) -> None:
        self.client = client


class _Query(_Operation[_INPUT, _OUTPUT]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated query definition."""
        return self.contract


class _Mutation(_Operation[_INPUT, _OUTPUT]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated mutation definition."""
        return self.contract

    def idempotency_key(self, call_id: CallID, _input: _INPUT) -> IdempotencyKey:
        """Use the same invocation identity for all attempts."""
        return IdempotencyKey(call_id)


class CreateEmailIdentityOperation(_Mutation[models.CreateEmailIdentityInput, models.CreatedEmailIdentity]):
    """Create an SES identity and return its verification metadata."""

    contract = contracts.CREATE_EMAIL_IDENTITY_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateEmailIdentityInput
    ) -> MutationAttempt[models.CreatedEmailIdentity]:
        """Submit a fenced identity creation request."""
        empty = models.CreatedEmailIdentity()
        name = input.email_identity
        if not _IDENTITY.fullmatch(name):
            return _defect(call, empty, "SES email identity name is invalid")
        return await _limited(
            self.client,
            call,
            self.contract,
            _IDENTITIES,
            {"EmailIdentity": name},
            "created",
            empty,
            empty,
            lambda body: _created_identity(name, body),
            "identity creation",
        )


class ListEmailIdentitiesOperation(_Query[models.ListEmailIdentitiesInput, models.EmailIdentityPage]):
    """List one regional page of email identities."""

    contract = contracts.LIST_EMAIL_IDENTITIES_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListEmailIdentitiesInput
    ) -> QueryAttempt[models.EmailIdentityPage]:
        """Return the identity page and continuation token."""
        empty = models.EmailIdentityPage()
        size = input.page_size or 100
        if not _valid_page(size, input.next_token, 1000):
            return _query_branch(
                call, empty, "defect", FailureKind.VALIDATION, "SES identity page size or token is invalid"
            )
        payload: dict[str, object] = {"NextToken": input.next_token} if input.next_token else {}
        payload["PageSize"] = size

        def decode(value: object) -> models.EmailIdentityPage:
            items, token = _page(value, "EmailIdentities", size)
            identities = []
            for wire in items:
                name, kind = _text(wire, "IdentityName"), _text(wire, "IdentityType")
                status = _text(wire, "VerificationStatus")
                if (
                    not _IDENTITY.fullmatch(name)
                    or kind not in ("EMAIL_ADDRESS", "DOMAIN")
                    or status
                    not in (
                        "PENDING",
                        "SUCCESS",
                        "FAILED",
                        "TEMPORARY_FAILURE",
                        "NOT_STARTED",
                    )
                ):
                    raise ValueError("invalid identity")
                identities.append(
                    models.EmailIdentitySummary(name, kind, status, _flag(wire, "SendingEnabled"))
                )
            return models.EmailIdentityPage(tuple(identities), token)

        return await _read(
            self.client, call, "/v2/email/list-identities", empty, "page", decode, payload=payload
        )


class DeleteEmailIdentityOperation(_Mutation[models.DeleteEmailIdentityInput, models.DeletedEmailIdentity]):
    """Delete a regional SES identity."""

    contract = contracts.DELETE_EMAIL_IDENTITY_DEFINITION

    async def invoke(
        self, call: Call, input: models.DeleteEmailIdentityInput
    ) -> MutationAttempt[models.DeletedEmailIdentity]:
        """Treat an absent identity as deleted."""
        empty = models.DeletedEmailIdentity()
        name = input.email_identity
        if not _IDENTITY.fullmatch(name):
            return _defect(call, empty, "SES email identity name is invalid")
        value = models.DeletedEmailIdentity(name)
        return await _safe(
            self.client,
            call,
            "DELETE",
            _IDENTITIES + "/" + _identity_path_segment(name),
            "deleted",
            value,
            value,
            name,
            accepted=(200, 204, 404),
        )


class SendEmailOperation(_Mutation[models.SendEmailInput, models.SentEmail]):
    """Send one simple text email with a bounded number of possible sends."""

    contract = contracts.SEND_EMAIL_DEFINITION

    async def invoke(self, call: Call, input: models.SendEmailInput) -> MutationAttempt[models.SentEmail]:
        """Return the SES message ID once a send is acknowledged."""
        empty = models.SentEmail()
        if not (
            _EMAIL.fullmatch(input.from_email_address)
            and _EMAIL.fullmatch(input.to_email_address)
            and _subject(input.subject)
            and 0 < _size(input.text_body) <= 100 * 1024
        ):
            return _defect(call, empty, "SES sender, recipient, subject, or text body is invalid")
        payload = {
            "FromEmailAddress": input.from_email_address,
            "Destination": {"ToAddresses": [input.to_email_address]},
            "Content": {
                "Simple": {
                    "Subject": {"Data": input.subject, "Charset": "UTF-8"},
                    "Body": {"Text": {"Data": input.text_body, "Charset": "UTF-8"}},
                }
            },
        }
        return await _limited(
            self.client, call, self.contract, _OUTBOUND, payload, "sent", empty, empty, _sent, "send", True
        )


class CreateEmailTemplateOperation(_Mutation[models.CreateEmailTemplateInput, models.EmailTemplate]):
    """Create a named email template with bounded dispatch."""

    contract = contracts.CREATE_EMAIL_TEMPLATE_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateEmailTemplateInput
    ) -> MutationAttempt[models.EmailTemplate]:
        """Return the supplied template when SES acknowledges creation."""
        empty = models.EmailTemplate()
        if not _NAME.fullmatch(input.template_name) or not _content_valid(input.content):
            return _defect(call, empty, "SES template name or content is invalid")
        value = models.EmailTemplate(input.template_name, input.content)
        payload = {"TemplateName": input.template_name, "TemplateContent": _content_wire(input.content)}
        return await _limited(
            self.client,
            call,
            self.contract,
            _TEMPLATES,
            payload,
            "created",
            empty,
            value,
            lambda _: (value, value.name),
            "template creation",
            True,
        )


class GetEmailTemplateOperation(_Query[models.GetEmailTemplateInput, models.EmailTemplate]):
    """Read one named SES email template."""

    contract = contracts.GET_EMAIL_TEMPLATE_DEFINITION

    async def invoke(
        self, call: Call, input: models.GetEmailTemplateInput
    ) -> QueryAttempt[models.EmailTemplate]:
        """Return the template or route an absent name to missing."""
        name = input.template_name
        empty = models.EmailTemplate()
        if not _NAME.fullmatch(name):
            return _query_branch(
                call, empty, "defect", FailureKind.VALIDATION, "SES template name is invalid"
            )

        def decode(value: object) -> models.EmailTemplate:
            wire = _object(value)
            if _text(wire, "TemplateName") not in ("", name):
                raise ValueError("SES returned another template")
            fields = _object(wire.get("TemplateContent"))
            content = models.EmailTemplateContent(
                _text(fields, "Subject"), _text(fields, "Text"), _text(fields, "Html")
            )
            if not _content_valid(content):
                raise ValueError("SES returned invalid template content")
            return models.EmailTemplate(name, content)

        return await _read(self.client, call, _TEMPLATES + "/" + name, empty, "found", decode, missing=True)


class ListEmailTemplatesOperation(_Query[models.ListEmailTemplatesInput, models.EmailTemplatePage]):
    """List one page of SES email template metadata."""

    contract = contracts.LIST_EMAIL_TEMPLATES_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListEmailTemplatesInput
    ) -> QueryAttempt[models.EmailTemplatePage]:
        """Return template names and UTC creation times."""
        empty = models.EmailTemplatePage()
        size = input.page_size or 10
        if not _valid_page(size, input.next_token, 100):
            return _query_branch(
                call, empty, "defect", FailureKind.VALIDATION, "SES template page size or token is invalid"
            )

        def decode(value: object) -> models.EmailTemplatePage:
            items, token = _page(value, "TemplatesMetadata", size)
            templates = []
            for wire in items:
                name, timestamp = _text(wire, "TemplateName"), wire.get("CreatedTimestamp")
                if (
                    not _NAME.fullmatch(name)
                    or not isinstance(timestamp, (int, float))
                    or isinstance(timestamp, bool)
                    or not 0 < timestamp <= 1e11
                ):
                    raise ValueError("SES returned invalid template metadata")
                templates.append(
                    models.EmailTemplateSummary(name, datetime.fromtimestamp(int(timestamp), UTC))
                )
            return models.EmailTemplatePage(tuple(templates), token)

        return await _read(
            self.client, call, _page_path(_TEMPLATES, size, input.next_token), empty, "page", decode
        )


class UpdateEmailTemplateOperation(_Mutation[models.UpdateEmailTemplateInput, models.EmailTemplate]):
    """Replace the content of a named SES email template."""

    contract = contracts.UPDATE_EMAIL_TEMPLATE_DEFINITION

    async def invoke(
        self, call: Call, input: models.UpdateEmailTemplateInput
    ) -> MutationAttempt[models.EmailTemplate]:
        """Return the replacement acknowledged by SES."""
        empty = models.EmailTemplate()
        if not _NAME.fullmatch(input.template_name) or not _content_valid(input.content):
            return _defect(call, empty, "SES template name or content is invalid")
        value = models.EmailTemplate(input.template_name, input.content)
        return await _safe(
            self.client,
            call,
            "PUT",
            _TEMPLATES + "/" + value.name,
            "updated",
            empty,
            value,
            value.name,
            {"TemplateContent": _content_wire(input.content)},
        )


class DeleteEmailTemplateOperation(_Mutation[models.DeleteEmailTemplateInput, models.DeletedEmailTemplate]):
    """Delete a named SES email template."""

    contract = contracts.DELETE_EMAIL_TEMPLATE_DEFINITION

    async def invoke(
        self, call: Call, input: models.DeleteEmailTemplateInput
    ) -> MutationAttempt[models.DeletedEmailTemplate]:
        """Treat a missing template as deleted."""
        return await _delete_template(self.client, call, _TEMPLATES, input.template_name)


class SendTemplatedEmailOperation(_Mutation[models.SendTemplatedEmailInput, models.SentEmail]):
    """Send one templated email with a bounded number of possible sends."""

    contract = contracts.SEND_TEMPLATED_EMAIL_DEFINITION

    async def invoke(
        self, call: Call, input: models.SendTemplatedEmailInput
    ) -> MutationAttempt[models.SentEmail]:
        """Return the message ID from an acknowledged templated send."""
        empty = models.SentEmail()
        if not (
            _EMAIL.fullmatch(input.from_email_address)
            and _EMAIL.fullmatch(input.to_email_address)
            and _NAME.fullmatch(input.template_name)
            and len(input.template_data) <= 100
        ):
            return _defect(call, empty, "SES sender, recipient, template name, or data is invalid")
        try:
            data = _json(dict(sorted(input.template_data.items())))
        except UnicodeEncodeError:
            return _defect(call, empty, "SES template data cannot be encoded")
        if len(data) > 100 * 1024:
            return _defect(call, empty, "SES template data exceeds 100 KiB")
        payload = {
            "FromEmailAddress": input.from_email_address,
            "Destination": {"ToAddresses": [input.to_email_address]},
            "Content": {"Template": {"TemplateName": input.template_name, "TemplateData": data.decode()}},
        }
        return await _limited(
            self.client,
            call,
            self.contract,
            _OUTBOUND,
            payload,
            "sent",
            empty,
            empty,
            _sent,
            "templated send",
            True,
        )


class CreateCustomVerificationEmailTemplateOperation(
    _Mutation[models.CreateCustomVerificationEmailTemplateInput, models.CustomVerificationEmailTemplate]
):
    """Create a custom SES verification template with bounded dispatch."""

    contract = contracts.CREATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.CreateCustomVerificationEmailTemplateInput,
    ) -> MutationAttempt[models.CustomVerificationEmailTemplate]:
        """Return the verification template acknowledged by SES."""
        value, empty = input.template, models.CustomVerificationEmailTemplate()
        if not _verification_valid(value):
            return _defect(call, empty, "SES verification template is invalid")
        return await _limited(
            self.client,
            call,
            self.contract,
            _CUSTOM_TEMPLATES,
            _verification_wire(value, include_name=True),
            "created",
            empty,
            value,
            lambda _: (value, value.name),
            "verification template creation",
            True,
        )


class GetCustomVerificationEmailTemplateOperation(
    _Query[models.GetCustomVerificationEmailTemplateInput, models.CustomVerificationEmailTemplate]
):
    """Read one named custom SES verification template."""

    contract = contracts.GET_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.GetCustomVerificationEmailTemplateInput,
    ) -> QueryAttempt[models.CustomVerificationEmailTemplate]:
        """Return the verified fields of a saved template or route missing."""
        empty = models.CustomVerificationEmailTemplate()
        name = input.template_name
        if not _NAME.fullmatch(name):
            return _query_branch(
                call, empty, "defect", FailureKind.VALIDATION, "SES template name is invalid"
            )

        def decode(value: object) -> models.CustomVerificationEmailTemplate:
            wire = _object(value)
            if _text(wire, "TemplateName") not in ("", name):
                raise ValueError("SES returned another template")
            result = models.CustomVerificationEmailTemplate(
                name,
                _text(wire, "FromEmailAddress"),
                _text(wire, "TemplateSubject"),
                _text(wire, "TemplateContent"),
                _text(wire, "SuccessRedirectionURL"),
                _text(wire, "FailureRedirectionURL"),
            )
            if not _verification_valid(result):
                raise ValueError("SES returned invalid verification template content")
            return result

        return await _read(
            self.client, call, _CUSTOM_TEMPLATES + "/" + name, empty, "found", decode, missing=True
        )


class ListCustomVerificationEmailTemplatesOperation(
    _Query[models.ListCustomVerificationEmailTemplatesInput, models.CustomVerificationEmailTemplatePage]
):
    """List one page of custom SES verification template summaries."""

    contract = contracts.LIST_CUSTOM_VERIFICATION_EMAIL_TEMPLATES_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.ListCustomVerificationEmailTemplatesInput,
    ) -> QueryAttempt[models.CustomVerificationEmailTemplatePage]:
        """Return names, senders, subjects, redirects, and the continuation token."""
        empty = models.CustomVerificationEmailTemplatePage()
        size = input.page_size or 10
        if not _valid_page(size, input.next_token, 50):
            return _query_branch(
                call, empty, "defect", FailureKind.VALIDATION, "SES template page size or token is invalid"
            )

        def decode(value: object) -> models.CustomVerificationEmailTemplatePage:
            items, token = _page(value, "CustomVerificationEmailTemplates", size)
            templates = []
            for wire in items:
                name, sender = _text(wire, "TemplateName"), _text(wire, "FromEmailAddress")
                if not _NAME.fullmatch(name) or not _EMAIL.fullmatch(sender):
                    raise ValueError("SES returned invalid verification template metadata")
                templates.append(
                    models.CustomVerificationEmailTemplateSummary(
                        name,
                        sender,
                        _text(wire, "TemplateSubject"),
                        _text(wire, "SuccessRedirectionURL"),
                        _text(wire, "FailureRedirectionURL"),
                    )
                )
            return models.CustomVerificationEmailTemplatePage(tuple(templates), token)

        return await _read(
            self.client, call, _page_path(_CUSTOM_TEMPLATES, size, input.next_token), empty, "page", decode
        )


class UpdateCustomVerificationEmailTemplateOperation(
    _Mutation[models.UpdateCustomVerificationEmailTemplateInput, models.CustomVerificationEmailTemplate]
):
    """Replace a custom SES verification template."""

    contract = contracts.UPDATE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.UpdateCustomVerificationEmailTemplateInput,
    ) -> MutationAttempt[models.CustomVerificationEmailTemplate]:
        """Return the replacement template acknowledged by SES."""
        empty, value = models.CustomVerificationEmailTemplate(), input.template
        if not _verification_valid(value):
            return _defect(call, empty, "SES verification template is invalid")
        return await _safe(
            self.client,
            call,
            "PUT",
            _CUSTOM_TEMPLATES + "/" + value.name,
            "updated",
            empty,
            value,
            value.name,
            _verification_wire(value, include_name=False),
        )


class DeleteCustomVerificationEmailTemplateOperation(
    _Mutation[models.DeleteCustomVerificationEmailTemplateInput, models.DeletedEmailTemplate]
):
    """Delete a named custom SES verification template."""

    contract = contracts.DELETE_CUSTOM_VERIFICATION_EMAIL_TEMPLATE_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.DeleteCustomVerificationEmailTemplateInput,
    ) -> MutationAttempt[models.DeletedEmailTemplate]:
        """Treat a missing verification template as deleted."""
        return await _delete_template(self.client, call, _CUSTOM_TEMPLATES, input.template_name)


class SendCustomVerificationEmailOperation(
    _Mutation[models.SendCustomVerificationEmailInput, models.SentEmail]
):
    """Send a custom SES verification email with bounded dispatch."""

    contract = contracts.SEND_CUSTOM_VERIFICATION_EMAIL_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.SendCustomVerificationEmailInput,
    ) -> MutationAttempt[models.SentEmail]:
        """Return the message ID from an acknowledged verification send."""
        empty = models.SentEmail()
        if (
            not _EMAIL.fullmatch(input.email_address)
            or not _NAME.fullmatch(input.template_name)
            or not (0 <= _size(input.configuration_set_name) <= 64)
        ):
            return _defect(
                call, empty, "SES verification recipient, template, or configuration set is invalid"
            )
        payload = {"EmailAddress": input.email_address, "TemplateName": input.template_name}
        if input.configuration_set_name:
            payload["ConfigurationSetName"] = input.configuration_set_name
        return await _limited(
            self.client,
            call,
            self.contract,
            "/v2/email/outbound-custom-verification-emails",
            payload,
            "sent",
            empty,
            empty,
            _sent,
            "verification send",
            True,
        )


async def _read(
    client: Client,
    call: Call,
    path: str,
    empty: _OUTPUT,
    branch: str,
    decode: Callable[[object], _OUTPUT],
    *,
    missing: bool = False,
    payload: dict[str, object] | None = None,
) -> QueryAttempt[_OUTPUT]:
    response = await client._request(
        call, "POST" if payload is not None else "GET", path, _json(payload) if payload is not None else None
    )
    if response.error == "credential":
        return _query_branch(
            call, empty, "defect", FailureKind.AUTHENTICATION, "SES credentials are unavailable"
        )
    if response.error == "request":
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT, "SES query request failed"))
    if _transient(response.status):
        return QueryAttempt.retry(
            _failure(call, _retry_kind(response.status), "SES request is temporarily unavailable"),
            response.retry_after,
        )
    if missing and response.status == 404:
        return QueryAttempt.branch_result("missing", empty, Receipt())
    if response.status != 200:
        return _query_branch(
            call,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"SES rejected HTTP {response.status}",
        )
    if response.error == "too_large":
        return _query_branch(
            call,
            empty,
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "SES response exceeded the configured limit",
        )
    if response.error:
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT, "SES response was interrupted"))
    try:
        return QueryAttempt.branch_result(branch, decode(json.loads(response.body)), Receipt())
    except (ValueError, OverflowError):
        return _query_branch(
            call, empty, "invalidResponse", FailureKind.PROTOCOL, "SES returned invalid JSON"
        )


async def _safe(
    client: Client,
    call: Call,
    method: str,
    path: str,
    branch: str,
    empty: _OUTPUT,
    value: _OUTPUT,
    identifier: str,
    payload: object = None,
    *,
    accepted: tuple[int, ...] = (200,),
) -> MutationAttempt[_OUTPUT]:
    response = await client._request(call, method, path, _json(payload) if payload is not None else None)
    attempt = call.context.attempt if call.context is not None else 1
    if response.error == "credential":
        error = _failure(call, FailureKind.AUTHENTICATION, "SES credentials are unavailable")
        if attempt > 1:
            return MutationAttempt.retry(error)
        return MutationAttempt.branch_result("defect", empty, Receipt(), error)
    if response.error == "request":
        return _retry(call, FailureKind.TRANSPORT, "SES request failed")
    if _transient(response.status):
        return _retry(
            call, _retry_kind(response.status), "SES request is temporarily unavailable", response.retry_after
        )
    if response.status in accepted and not response.error:
        return MutationAttempt.branch_result(branch, value, _receipt(call, identifier))
    if attempt == 1 and _definite_refusal(response):
        return MutationAttempt.branch_result(
            "providerRejected",
            empty,
            Receipt(),
            _failure(call, FailureKind.PROVIDER_REJECTION, f"SES rejected HTTP {response.status}"),
        )
    return _retry(call, FailureKind.TRANSPORT, "SES write outcome is unknown")


async def _delete_template(
    client: Client,
    call: Call,
    path: str,
    name: str,
) -> MutationAttempt[models.DeletedEmailTemplate]:
    empty = models.DeletedEmailTemplate()
    if not _NAME.fullmatch(name):
        return _defect(call, empty, "SES template name is invalid")
    return await _safe(
        client,
        call,
        "DELETE",
        path + "/" + name,
        "deleted",
        empty,
        models.DeletedEmailTemplate(name),
        name,
        accepted=(200, 404),
    )


async def _limited(
    client: Client,
    call: Call,
    contract: MutationDefinition,
    path: str,
    payload: object,
    branch: str,
    empty: _OUTPUT,
    uncertain: _OUTPUT,
    decode: Callable[[bytes], tuple[_OUTPUT, str]],
    subject: str,
    reflected_is_protocol: bool = False,
) -> MutationAttempt[_OUTPUT]:
    try:
        fence = Fence(call, contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        encoded = _json(payload)
    except ValueError:
        return _mutation_branch(
            call, empty, "defect", FailureKind.LOCAL_DEFECT, f"SES {subject} could not be initialized"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(call, FailureKind.AVAILABILITY, f"SES {subject} checkpoint is unavailable")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(
            uncertain,
            _failure(call, FailureKind.TRANSPORT, f"SES {subject} could not be confirmed after the send cap"),
            Receipt(),
        )
    credentials = await client._signing_credentials(call)
    if credentials is None:
        try:
            await fence.record_not_sent()
        except DispatchNotAllowedError:
            pass  # There is no eligible checkpoint to change.
        except CheckpointError:
            return _retry(call, FailureKind.AVAILABILITY, "SES unsent checkpoint could not be recorded")
        kind = FailureKind.AUTHENTICATION
        if decision.prior_send_upper_bound:
            return _retry(call, kind, "SES credentials are unavailable after an earlier send")
        return _mutation_branch(call, empty, "defect", kind, "SES credentials are unavailable or invalid")

    def unknown(kind: FailureKind, message: str) -> MutationAttempt[_OUTPUT]:
        error = _failure(call, kind, message)
        if decision.prior_send_upper_bound + 1 >= call.max_sends:
            return MutationAttempt.uncertain(uncertain, error, Receipt())
        return MutationAttempt.retry(error)

    async def dispatch(_: datetime) -> _Exchange:
        return await client._request(call, "POST", path, encoded, credentials=credentials)

    try:
        response = await fence.dispatch(dispatch)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _retry(call, FailureKind.AVAILABILITY, f"SES {subject} dispatch checkpoint is unavailable")
    except TimeoutError:
        return unknown(FailureKind.TRANSPORT, f"SES {subject} outcome is unknown")

    if response.status in (429, 503):
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return _retry(call, FailureKind.AVAILABILITY, "SES resend checkpoint could not be recorded")
        return _retry(
            call, _retry_kind(response.status), "SES asked the connector to retry", response.retry_after
        )
    if response.error == "credential" and reflected_is_protocol:
        return unknown(FailureKind.PROTOCOL, "SES response repeated a credential")
    if response.error or response.status == 408 or response.status >= 500:
        return unknown(FailureKind.TRANSPORT, f"SES {subject} outcome is unknown")
    if response.status != 200:
        if decision.prior_send_upper_bound or not _definite_refusal(response):
            return unknown(FailureKind.TRANSPORT, f"SES {subject} response is inconclusive")
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return _retry(call, FailureKind.AVAILABILITY, "SES refusal checkpoint is unavailable")
        return _mutation_branch(
            call, empty, "providerRejected", FailureKind.PROVIDER_REJECTION, f"SES rejected {subject}"
        )
    try:
        value, identifier = decode(response.body)
    except ValueError:
        return unknown(FailureKind.PROTOCOL, f"SES {subject} response is invalid")
    return MutationAttempt.branch_result(branch, value, _receipt(call, identifier))


def _created_identity(name: str, body: bytes) -> tuple[models.CreatedEmailIdentity, str]:
    wire = _object(json.loads(body))
    kind = _text(wire, "IdentityType")
    attributes = _object(wire.get("DkimAttributes") or {})
    tokens = attributes.get("Tokens")
    if tokens is None:
        tokens = []
    if (
        kind not in ("DOMAIN", "EMAIL_ADDRESS")
        or not isinstance(tokens, list)
        or len(tokens) > 3
        or any(not isinstance(token, str) or not 0 < _size(token) <= 256 for token in tokens)
    ):
        raise ValueError("SES returned invalid identity creation metadata")
    return models.CreatedEmailIdentity(
        name, kind, _flag(wire, "VerifiedForSendingStatus"), tuple(tokens)
    ), name


def _sent(body: bytes) -> tuple[models.SentEmail, str]:
    identifier = _text(_object(json.loads(body)), "MessageId")
    if not 0 < _size(identifier) <= 512:
        raise ValueError("SES returned an invalid message ID")
    return models.SentEmail(identifier), identifier


def _verification_valid(value: models.CustomVerificationEmailTemplate) -> bool:
    return bool(
        _NAME.fullmatch(value.name)
        and _EMAIL.fullmatch(value.from_email_address)
        and _subject(value.subject)
        and 0 < _size(value.content) < 10 * 1024 * 1024
        and all(_absolute_url(url) for url in (value.success_redirection_url, value.failure_redirection_url))
    )


def _absolute_url(value: str) -> bool:
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        return False
    try:
        url = urlsplit(value)
        if url.netloc:
            _ = url.port
        return url.scheme in ("http", "https") and bool(url.netloc) and " " not in url.netloc
    except ValueError:
        return False


def _content_valid(value: models.EmailTemplateContent) -> bool:
    return bool(
        _subject(value.subject)
        and (value.text or value.html)
        and all(0 <= _size(text) <= 100 * 1024 for text in (value.text, value.html))
    )


def _subject(value: str) -> bool:
    return 0 < _size(value) <= 998 and "\r" not in value and "\n" not in value


def _size(value: str) -> int:
    try:
        return len(value.encode())
    except UnicodeEncodeError:
        return -1


def _verification_wire(
    value: models.CustomVerificationEmailTemplate, *, include_name: bool
) -> dict[str, str]:
    return {
        **({"TemplateName": value.name} if include_name else {}),
        "FromEmailAddress": value.from_email_address,
        "TemplateSubject": value.subject,
        "TemplateContent": value.content,
        "SuccessRedirectionURL": value.success_redirection_url,
        "FailureRedirectionURL": value.failure_redirection_url,
    }


def _content_wire(value: models.EmailTemplateContent) -> dict[str, str]:
    return {
        "Subject": value.subject,
        **({"Text": value.text} if value.text else {}),
        **({"Html": value.html} if value.html else {}),
    }


def _json(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        .translate(_HTML_ESCAPES)
        .encode()
    )


def _valid_page(size: int, token: str, maximum: int) -> bool:
    return (
        type(size) is int
        and 1 <= size <= maximum
        and 0 <= _size(token) <= 4096
        and "\r" not in token
        and "\n" not in token
    )


def _page_path(path: str, size: int, token: str) -> str:
    query = {"NextToken": token} if token else {}
    query["PageSize"] = str(size)
    return path + "?" + urlencode(query)


def _page(value: object, key: str, size: int) -> tuple[list[dict[str, Any]], str]:
    wire = _object(value)
    items = wire.get(key)
    token = _text(wire, "NextToken")
    if not isinstance(items, list) or len(items) > size or _size(token) > 4096:
        raise ValueError("SES returned an invalid page")
    return [_object(item) for item in items], token


def _object(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("SES response is missing an object")
    return value


def _text(value: dict[str, Any], key: str) -> str:
    text = value.get(key)
    if text is None:
        return ""
    if not isinstance(text, str):
        raise ValueError("SES returned invalid text")
    return text


def _flag(value: dict[str, Any], key: str) -> bool:
    flag = value.get(key)
    if flag is None:
        return False
    if type(flag) is not bool:
        raise ValueError("SES returned an invalid boolean")
    return flag


def _transient(status: int) -> bool:
    return status in (408, 429) or status >= 500


def _retry_kind(status: int) -> FailureKind:
    return FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in _REFUSALS:
        return False
    try:
        wire = _object(json.loads(response.body))
        message_type = _text(wire, "__type")
        code = _text(wire, "code")
        return bool(message_type or code)
    except ValueError:
        return False


def _failure(call: Call, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amazon-ses", call.operation.operation_id, message)


def _receipt(call: Call, identifier: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        provider="amazon-ses",
        idempotency_key=call.idempotency_key,
        provider_object_id=identifier,
    )


def _query_branch(
    call: Call, empty: _OUTPUT, branch: str, kind: FailureKind, message: str
) -> QueryAttempt[_OUTPUT]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(call, kind, message))


def _mutation_branch(
    call: Call, empty: _OUTPUT, branch: str, kind: FailureKind, message: str
) -> MutationAttempt[_OUTPUT]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(call, kind, message))


def _defect(call: Call, empty: _OUTPUT, message: str) -> MutationAttempt[_OUTPUT]:
    return _mutation_branch(call, empty, "defect", FailureKind.VALIDATION, message)


def _retry(call: Call, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_OUTPUT]:
    return MutationAttempt.retry(_failure(call, kind, message), delay)
