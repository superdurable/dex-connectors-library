# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Encode Close creation requests with the provider's field names and limits."""

import ipaddress
import re

from . import _replacement_fields as fields
from ._records import has_record_id
from .models import (
    CreateContactInput,
    CreateEmailInput,
    CreateLeadInput,
    CreateNoteInput,
    CreateOpportunityInput,
    CreateSMSInput,
    CreateTaskInput,
    LogCallInput,
)


def _text(value: str, maximum: int, *, optional: bool = False) -> str | None:
    if not isinstance(value, str):
        raise ValueError
    return fields._text(value, maximum, allow_blank=optional) if value or not optional else None


def _lead(identity: str) -> str:
    if not has_record_id(identity, "lead_"):
        raise ValueError
    return identity


def lead(input: CreateLeadInput) -> dict[str, object]:
    return fields._present(
        name=_text(input.name, 255), description=_text(input.description, 10000, optional=True)
    )


def contact(input: CreateContactInput) -> dict[str, object]:
    return fields._present(
        lead_id=_lead(input.lead_id),
        name=_text(input.name, 1000),
        title=_text(input.title, 1000, optional=True),
    )


def opportunity(input: CreateOpportunityInput) -> dict[str, object]:
    cents = input.value_cents
    if cents is not None and (type(cents) is not int or not 0 <= cents < 2**63):
        raise ValueError
    if input.value_period not in ("", "one_time", "monthly", "annual"):
        raise ValueError
    return fields._present(
        lead_id=_lead(input.lead_id),
        value=cents,
        status_id=fields._id(input.status_id or None, "stat_"),
        value_period=input.value_period or None,
    )


def task(input: CreateTaskInput) -> dict[str, object]:
    return fields._present(
        _type="lead",
        lead_id=_lead(input.lead_id),
        text=_text(input.text, 10000),
        assigned_to=fields._id(input.assigned_to or None, "user_"),
        date=fields._date(input.date or None),
    )


def note(input: CreateNoteInput) -> dict[str, object]:
    return fields._present(
        lead_id=_lead(input.lead_id),
        note=_text(input.note, 100000),
        title=_text(input.title, 1000, optional=True),
        pinned=fields._flag(input.pinned) or None,
    )


def _phone(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"\+[1-9][0-9]{1,14}", value):
        raise ValueError
    return value


def call(input: LogCallInput) -> dict[str, object]:
    if (
        input.direction not in ("inbound", "outbound")
        or type(input.duration_seconds) is not int
        or not 0 <= input.duration_seconds <= 604800
    ):
        raise ValueError
    return fields._present(
        lead_id=_lead(input.lead_id),
        direction=input.direction,
        duration=input.duration_seconds,
        phone=_phone(input.phone) if input.phone else None,
        note=_text(input.note, 100000, optional=True),
    )


def _atom(value: str) -> bool:
    specials = '()<>[]:;@\\,"'
    return (
        bool(value)
        and not (value.startswith(".") or value.endswith(".") or ".." in value)
        and all(char not in specials and (0x21 <= ord(char) <= 0x7E or ord(char) >= 128) for char in value)
    )


def _email_address(value: str) -> bool:
    if not isinstance(value, str) or len(value.encode()) > 320:
        return False
    local, _, domain = value.partition("@")
    if not _atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]") and "%" not in domain:
        try:
            ipaddress.ip_address(domain[1:-1])
        except ValueError:
            return False
        return True
    return _atom(domain)


def email(input: CreateEmailInput) -> dict[str, object]:
    if (
        input.status not in ("draft", "outbox")
        or not 1 <= len(input.to) <= 50
        or (input.status == "outbox" or input.sender)
        and not _email_address(input.sender)
    ):
        raise ValueError
    body = fields._present(
        lead_id=_lead(input.lead_id),
        status=input.status,
        sender=input.sender or None,
        to=input.to,
        subject=_text(input.subject, 1000),
        body_text=_text(input.body_text, 1048576),
    )
    if not all(_email_address(recipient) for recipient in input.to):
        raise ValueError("recipient address is invalid")
    return body


def sms(input: CreateSMSInput) -> dict[str, object]:
    if input.status not in ("draft", "outbox"):
        raise ValueError
    return fields._present(
        lead_id=_lead(input.lead_id),
        status=input.status,
        local_phone=_phone(input.local_phone),
        remote_phone=_phone(input.remote_phone),
        text=_text(input.text, 10000),
    )
