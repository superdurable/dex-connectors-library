# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Validate absolute replacement fields and preserve explicit zero values."""

import calendar
import re

from . import _records
from .models import (
    UpdateCallInput,
    UpdateContactInput,
    UpdateEmailDraftInput,
    UpdateLeadInput,
    UpdateMeetingInput,
    UpdateNoteInput,
    UpdateOpportunityInput,
    UpdateSMSDraftInput,
    UpdateTaskInput,
)

_SPACE = (
    "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
    "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


def _text(value: str | None, maximum: int, *, allow_blank: bool = False) -> str | None:
    if value is not None and (
        not isinstance(value, str)
        or len(value.encode()) > maximum
        or (not allow_blank and not value.strip(_SPACE))
    ):
        raise ValueError
    return value


def _flag(value: bool | None) -> bool | None:
    if value is not None and not isinstance(value, bool):
        raise ValueError
    return value


def _id(value: str | None, prefix: str) -> str | None:
    if value is not None and not _records.has_record_id(value, prefix):
        raise ValueError
    return value


def _present(**fields: object) -> dict[str, object]:
    selected = {name: value for name, value in fields.items() if value is not None}
    if not selected:
        raise ValueError
    return selected


def lead(input: UpdateLeadInput) -> dict[str, object]:
    return _present(
        name=_text(input.name, 255), description=_text(input.description, 10000, allow_blank=True)
    )


def contact(input: UpdateContactInput) -> dict[str, object]:
    return _present(name=_text(input.name, 1000), title=_text(input.title, 1000, allow_blank=True))


def opportunity(input: UpdateOpportunityInput) -> dict[str, object]:
    cents = input.value_cents
    if cents is not None and (type(cents) is not int or not 0 <= cents < 2**63):
        raise ValueError
    return _present(value=cents, status_id=_id(input.status_id, "stat_"))


def task(input: UpdateTaskInput) -> dict[str, object]:
    date = _date(input.date)
    return _present(
        text=_text(input.text, 10000),
        is_complete=_flag(input.is_complete),
        date=date,
        assigned_to=_id(input.assigned_to, "user_"),
    )


def note(input: UpdateNoteInput) -> dict[str, object]:
    return _present(
        note=_text(input.note, 100000),
        title=_text(input.title, 1000, allow_blank=True),
        pinned=_flag(input.pinned),
    )


def call(input: UpdateCallInput) -> dict[str, object]:
    return _present(
        note=_text(input.note, 100000, allow_blank=True), outcome_id=_id(input.outcome_id, "outcome_")
    )


def email(input: UpdateEmailDraftInput) -> dict[str, object]:
    return _present(subject=_text(input.subject, 1000), body_text=_text(input.body_text, 1048576))


def sms(input: UpdateSMSDraftInput) -> dict[str, object]:
    return _present(text=_text(input.text, 10000))


def meeting(input: UpdateMeetingInput) -> dict[str, object]:
    return _present(
        user_note_html=_text(input.user_note_html, 100000, allow_blank=True),
        outcome_id=_id(input.outcome_id, "outcome_"),
    )


def _date(date: str | None) -> str | None:
    if date is not None and date != "":
        if not isinstance(date, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
            raise ValueError
        year, month, day = map(int, date.split("-"))
        if not 1 <= month <= 12 or not 1 <= day <= calendar.monthrange(year, month)[1]:
            raise ValueError
    return date
