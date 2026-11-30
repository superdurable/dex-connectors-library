# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Close record paths and projections from provider JSON into Dex result models."""

import re
from collections.abc import Callable
from typing import Any, TypeVar

from .models import (
    CallActivity,
    Contact,
    EmailActivity,
    MeetingActivity,
    Note,
    Opportunity,
    SMSActivity,
    Task,
)

Record = TypeVar("Record")
Page = TypeVar("Page")
_SAFE_KEY = re.compile(r"[A-Za-z0-9_-]{1,128}")


def has_record_id(value: object, prefix: str) -> bool:
    return isinstance(value, str) and value.startswith(prefix) and _SAFE_KEY.fullmatch(value) is not None


def record_path(collection: str, identity: str, prefix: str, message: str) -> str:
    if not has_record_id(identity, prefix):
        raise ValueError(message)
    return f"{collection}{identity}/"


def lead_page_path(collection: str, lead_id: str, skip: int, limit: int, maximum_limit: int = 100) -> str:
    if (
        not has_record_id(lead_id, "lead_")
        or type(skip) is not int
        or type(limit) is not int
        or not 0 <= skip <= 2**63 - 1
        or not 0 <= limit <= maximum_limit
    ):
        raise ValueError("leadId, skip, or limit is invalid")
    task_type = "&_type=lead" if collection == "/task/" else ""
    return f"{collection}?_limit={limit or 100}&_skip={skip}{task_type}&lead_id={lead_id}"


def _fields(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError
    return {key.casefold(): field for key, field in value.items()}


def _text(row: dict[str, Any], name: str) -> str:
    field = row.get(name)
    if field is None:
        return ""
    if not isinstance(field, str):
        raise ValueError
    return field


def _flag(row: dict[str, Any], name: str) -> bool:
    field = row.get(name)
    if field is None:
        return False
    if not isinstance(field, bool):
        raise ValueError
    return field


def _integer(row: dict[str, Any], name: str) -> int | None:
    field = row.get(name)
    if field is None:
        return None
    if type(field) is not int or not -(2**63) <= field < 2**63:
        raise ValueError
    return field


def _record_fields(document: object, prefix: str) -> dict[str, Any]:
    row = _fields(document)
    if not has_record_id(row.get("id"), prefix) or not has_record_id(row.get("lead_id"), "lead_"):
        raise ValueError
    return row


def decode_page(
    document: object, decode: Callable[[object], Record], page: Callable[[tuple[Record, ...], bool], Page]
) -> Page:
    fields = _fields(document)
    rows = fields.get("data")
    if not isinstance(rows, list):
        raise ValueError
    return page(tuple(decode(row) for row in rows), _flag(fields, "has_more"))


def decode_contact(document: object) -> Contact:
    row = _record_fields(document, "cont_")
    name, display = _text(row, "name"), _text(row, "display_name")
    return Contact(row["id"], name or display, row["lead_id"])


def decode_opportunity(document: object) -> Opportunity:
    row = _record_fields(document, "oppo_")
    value = _integer(row, "value")
    if (value is not None and value < 0) or not has_record_id(row.get("status_id"), "stat_"):
        raise ValueError
    return Opportunity(row["id"], row["lead_id"], value, row["status_id"])


def decode_task(document: object) -> Task:
    row = _record_fields(document, "task_")
    return Task(row["id"], row["lead_id"], _text(row, "text"), _flag(row, "is_complete"))


def decode_note(document: object) -> Note:
    row = _record_fields(document, "acti_")
    return Note(row["id"], row["lead_id"], _text(row, "note"), _text(row, "title"), _flag(row, "pinned"))


def decode_call(document: object) -> CallActivity:
    row = _record_fields(document, "acti_")
    return CallActivity(
        row["id"],
        row["lead_id"],
        _text(row, "direction"),
        _text(row, "status"),
        _integer(row, "duration"),
        _text(row, "note"),
    )


def decode_email(document: object) -> EmailActivity:
    row = _record_fields(document, "acti_")
    recipients = row.get("to")
    if recipients is not None and (
        not isinstance(recipients, list)
        or any(value is not None and not isinstance(value, str) for value in recipients)
    ):
        raise ValueError
    return EmailActivity(
        row["id"],
        row["lead_id"],
        _text(row, "status"),
        _text(row, "subject"),
        _text(row, "body_text"),
        _text(row, "sender"),
        tuple(value or "" for value in recipients or ()),
    )


def decode_sms(document: object) -> SMSActivity:
    row = _record_fields(document, "acti_")
    return SMSActivity(
        row["id"],
        row["lead_id"],
        _text(row, "status"),
        _text(row, "text"),
        _text(row, "local_phone"),
        _text(row, "remote_phone"),
    )


def decode_meeting(document: object) -> MeetingActivity:
    row = _record_fields(document, "acti_")
    return MeetingActivity(
        row["id"],
        row["lead_id"],
        _text(row, "title"),
        _text(row, "status"),
        _text(row, "starts_at"),
        _text(row, "ends_at"),
        _text(row, "user_note_html"),
    )
