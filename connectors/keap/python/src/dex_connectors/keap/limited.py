# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Keap writes with durable limits on possible sends."""

from __future__ import annotations

import re
from base64 import b64encode
from collections.abc import Callable
from datetime import date, datetime
from typing import TYPE_CHECKING

from dex_connectors.sdk import Call, FailureKind, MutationAttempt, Receipt
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated import definitions, models
from .client import _Exchange
from .mutations import _definite_refusal, _Input, _json, _Mutation, _Output, _required_text, _valid_ids
from .queries import _company, _email, _note, _order, _product

if TYPE_CHECKING:
    from .client import Client

_ORDER_TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})"
    r"(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))"
)


class _LimitedWrite(_Mutation[_Input, _Output]):
    async def _send_limited(
        self,
        call: Call,
        path: str,
        payload: dict[str, object],
        decode: Callable[[_Exchange], _Output],
        statuses: tuple[int, ...] = (200, 201),
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._terminal("defect", FailureKind.LOCAL_DEFECT, "Keap dispatch fence unavailable")
        decision = await fence.decide()
        prior = decision.prior_send_upper_bound
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.TRANSPORT, "Keap dispatch checkpoint is unreadable")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._uncertain(FailureKind.TRANSPORT, "An earlier Keap write may have succeeded")

        async def send(_: datetime) -> _Exchange:
            return await self._client._request(call, "POST", path, payload)

        try:
            response = await fence.dispatch(send)
        except WriteWindowTimeoutError as error:
            response = _Exchange(status=error.observed_status or 0, error="interrupted")
        except TimeoutError:
            response = _Exchange(error="interrupted")
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return self._retry(FailureKind.AVAILABILITY, "Keap request could not start")

        status, delay = response.status, response.retry_after
        can_resend = prior + 1 < call.max_sends
        if response.error == "credential":
            if prior:
                return self._uncertain(FailureKind.AUTHENTICATION, "An earlier Keap write may have succeeded")
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Keap credentials are unavailable")
        if status in (429, 503):
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Keap resend checkpoint is unavailable")
            return self._retry(FailureKind.AVAILABILITY, "Keap did not process the request", delay)
        if response.error or status == 408 or status >= 500:
            return self._unconfirmed(
                can_resend, FailureKind.TRANSPORT, "Keap write outcome is unknown", delay
            )
        if status not in statuses:
            if path.startswith("/rest/v2/emails") and 200 <= status < 300:
                return self._unconfirmed(
                    can_resend, FailureKind.PROTOCOL, "Keap write confirmation is invalid", delay
                )
            if not _definite_refusal(status, response.body):
                return self._unconfirmed(
                    can_resend, FailureKind.TRANSPORT, "Keap write outcome is unknown", delay
                )
            if prior:
                return self._uncertain(FailureKind.TRANSPORT, "An earlier Keap write may have succeeded")
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Keap refusal checkpoint is unavailable")
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Keap rejected the write"
            )
        try:
            output = decode(response)
        except ValueError:
            return self._unconfirmed(
                can_resend, FailureKind.PROTOCOL, "Keap write confirmation is invalid", delay
            )
        return MutationAttempt.branch_result(self._branch, output, Receipt())

    def _uncertain(self, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(self._empty(), self._failure(kind, message), Receipt())

    def _unconfirmed(
        self, can_resend: bool, kind: FailureKind, message: str, delay: float
    ) -> MutationAttempt[_Output]:
        if can_resend:
            return self._retry(kind, message, delay)
        return self._uncertain(kind, message)


def _valid_order_time(value: str) -> bool:
    match = _ORDER_TIMESTAMP.fullmatch(value)
    if match is None:
        return False
    year, month, day, hour, minute, second = (int(match[index]) for index in range(1, 7))
    if hour > 23 or minute > 59 or second > 59 or int(match[7] or 0) > 24 or int(match[8] or 0) > 60:
        return False
    try:
        date(year or 400, month, day)
    except ValueError:
        return False
    return True


class CreateCompanyOperation(_LimitedWrite[models.CompanyNameInput, models.CompanyProfile]):
    """Create a Keap company with a bounded resend budget."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_COMPANY_DEFINITION, models.CompanyProfile, "created")

    async def invoke(
        self, call: Call, input: models.CompanyNameInput
    ) -> MutationAttempt[models.CompanyProfile]:
        """Validate inputs and execute the bounded Keap write."""
        if not _required_text(input.name):
            return self._invalid()
        return await self._send_limited(
            call,
            "/rest/v2/companies",
            {"company_name": input.name},
            lambda response: _company(_json(response.body)),
        )


class CreateContactNoteOperation(_LimitedWrite[models.CreateContactNoteInput, models.ContactNote]):
    """Add a note to a Keap contact with bounded sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_CONTACT_NOTE_DEFINITION, models.ContactNote, "created")

    async def invoke(
        self, call: Call, input: models.CreateContactNoteInput
    ) -> MutationAttempt[models.ContactNote]:
        """Validate inputs and execute the bounded Keap write."""
        if (
            not _valid_ids(input.contact_id, input.user_id)
            or not _required_text(input.title)
            or len(input.text.encode()) > 16384
        ):
            return self._invalid()
        payload: dict[str, object] = {"user_id": input.user_id, "title": input.title, "text": input.text}
        return await self._send_limited(
            call,
            f"/rest/v2/contacts/{input.contact_id}/notes",
            payload,
            lambda response: _note(_json(response.body)),
        )


class CreateOrderOperation(_LimitedWrite[models.CreateOrderInput, models.OrderProfile]):
    """Create an order with one product and bounded sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_ORDER_DEFINITION, models.OrderProfile, "created")

    async def invoke(
        self, call: Call, input: models.CreateOrderInput
    ) -> MutationAttempt[models.OrderProfile]:
        """Validate inputs and execute the bounded Keap write."""
        if (
            not _valid_ids(input.contact_id, input.product_id)
            or not 1 <= input.quantity <= 1000
            or not _required_text(input.title)
            or input.order_type not in ("ONLINE", "OFFLINE")
            or not _valid_order_time(input.order_time)
        ):
            return self._invalid()
        payload: dict[str, object] = {
            "contact_id": input.contact_id,
            "order_title": input.title,
            "order_time": input.order_time,
            "order_type": input.order_type,
            "order_items": [{"product_id": input.product_id, "quantity": input.quantity}],
        }
        return await self._send_limited(
            call, "/rest/v2/orders", payload, lambda response: _order(_json(response.body))
        )


class CreateProductOperation(_LimitedWrite[models.CreateProductInput, models.ProductProfile]):
    """Create a Keap product with bounded sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_PRODUCT_DEFINITION, models.ProductProfile, "created")

    async def invoke(
        self, call: Call, input: models.CreateProductInput
    ) -> MutationAttempt[models.ProductProfile]:
        """Validate inputs and execute the bounded Keap write."""
        if (
            not _required_text(input.name)
            or not _required_text(input.short_description, 4096)
            or len(input.sku.encode()) > 128
            or not 0 <= input.price_minor < 2**63
        ):
            return self._invalid()
        payload: dict[str, object] = {
            "name": input.name,
            "short_description": input.short_description,
            "sku": input.sku,
            "price": input.price_minor,
        }
        return await self._send_limited(
            call, "/rest/v2/products", payload, lambda response: _product(_json(response.body))
        )


class CreateEmailRecordOperation(_LimitedWrite[models.CreateEmailRecordInput, models.EmailRecord]):
    """Record an email that was already sent outside Keap."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_EMAIL_RECORD_DEFINITION, models.EmailRecord, "created")

    async def invoke(
        self, call: Call, input: models.CreateEmailRecordInput
    ) -> MutationAttempt[models.EmailRecord]:
        """Validate inputs and execute the bounded Keap write."""
        address = input.sent_to_address
        if (
            not _valid_ids(input.contact_id)
            or len(address.encode()) > 254
            or "@" not in address
            or any(character in address for character in " \r\n\t")
            or not _required_text(input.subject, 998)
        ):
            return self._invalid()
        payload: dict[str, object] = {
            "contact_id": input.contact_id,
            "sent_to_address": address,
            "subject": input.subject,
        }
        return await self._send_limited(
            call, "/rest/v2/emails", payload, lambda response: _email(_json(response.body))
        )


class SendEmailOperation(_LimitedWrite[models.SendEmailInput, models.EmailSendReceipt]):
    """Send one email to one Keap contact with bounded sends."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.SEND_EMAIL_DEFINITION, models.EmailSendReceipt, "sent")

    async def invoke(
        self, call: Call, input: models.SendEmailInput
    ) -> MutationAttempt[models.EmailSendReceipt]:
        """Validate inputs and execute the bounded Keap write."""
        if (
            not _valid_ids(input.contact_id, input.user_id)
            or not _required_text(input.subject, 998)
            or not _required_text(input.plain_content, 65536)
        ):
            return self._invalid()
        payload: dict[str, object] = {
            "contacts": [input.contact_id],
            "user_id": input.user_id,
            "subject": input.subject,
            "plain_content": b64encode(input.plain_content.encode()).decode("ascii"),
        }
        return await self._send_limited(
            call,
            "/rest/v2/emails:send",
            payload,
            lambda _: models.EmailSendReceipt(input.contact_id, True),
            (200, 204),
        )
