# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Project bounded provider records onto the public Basecamp resource types."""

import re
from typing import Any

from . import models

# Go's time.Parse accepts fractional seconds with a period or comma.
_DATE = r"([0-9]{4})-([0-9]{2})-([0-9]{2})"
_TIME = r"T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,]([0-9]+))?(Z|[+-][0-9]{2}:[0-9]{2})"
_SPACE = (
    "\t\n\v\f\r \u0085\u00a0\u1680"
    + "".join(chr(n) for n in range(0x2000, 0x200B))
    + "\u2028\u2029\u202f\u205f\u3000"
)


def calendar_instant(value: str, all_day: bool) -> tuple[int, int]:
    """Parse the calendar value into seconds and nanoseconds for chronological comparisons."""
    match = re.fullmatch(_DATE if all_day else _DATE + _TIME, value)
    if match is None:
        raise ValueError("invalid calendar timestamp")
    year, month, day = (int(part) for part in match.groups()[:3])
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    months = (31, 28 + int(leap), 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    if not 1 <= month <= 12 or not 1 <= day <= months[month - 1]:
        raise ValueError("invalid calendar date")
    days = (
        365 * year
        + (year + 3) // 4
        - (year + 99) // 100
        + (year + 399) // 400
        + sum(months[: month - 1])
        + day
    )
    if all_day:
        return days * 86400, 0
    hour, minute, second = (int(part) for part in match.groups()[3:6])
    if hour > 23 or minute > 59 or second > 59:
        raise ValueError("invalid calendar time")
    fraction, zone = match.groups()[6:]
    if zone != "Z":
        hours, minutes = int(zone[1:3]), int(zone[4:])
        if hours > 24 or minutes > 60:
            raise ValueError("invalid calendar offset")
        minute -= (1 if zone[0] == "+" else -1) * (60 * hours + minutes)
    return days * 86400 + hour * 3600 + minute * 60 + second, int((fraction or "")[:9].ljust(9, "0"))


def resource_id(value: str) -> str:
    """Validate a positive Basecamp resource ID of up to sixteen ASCII digits."""
    if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]{0,15}", value):
        raise ValueError("invalid resource identifier")
    return value



def _identifier(row: dict[str, Any], expected: str = "") -> str:
    value = row.get("id", 0)
    if value <= 0 or (expected and str(value) != expected):
        raise ValueError("invalid resource ID")
    return str(value)


def _text(row: dict[str, Any], field: str, *, trim: bool = True) -> str:
    value: str = row.get(field, "")
    if not (value.strip(_SPACE) if trim else value):
        raise ValueError("missing resource text")
    return value


def project(row: dict[str, Any], expected: str) -> models.Project:
    tools = {item.get("name"): str(item["id"]) for item in row.get("dock") or () if item.get("id", 0) > 0}
    return models.Project(
        _identifier(row, expected),
        _text(row, "name", trim=False),
        tools.get("todoset", ""),
        tools.get("message_board", ""),
        tools.get("schedule", ""),
    )


def person(row: dict[str, Any], expected: str) -> models.Person:
    return models.Person(_identifier(row, expected), _text(row, "name"), row.get("email_address", ""))


def message(row: dict[str, Any], expected: str) -> models.Message:
    return models.Message(
        _identifier(row, expected),
        _text(row, "title"),
        row.get("content", ""),
        _text(row, "status", trim=False),
    )


def todo_list(row: dict[str, Any], expected: str) -> models.TodoList:
    return models.TodoList(_identifier(row, expected), _text(row, "title"), row.get("description", ""))


def todo(row: dict[str, Any], expected: str) -> models.Todo:
    return models.Todo(
        _identifier(row, expected),
        _text(row, "content"),
        row.get("completed", False),
        row.get("description", ""),
        row.get("due_on", ""),
        row.get("starts_on", ""),
        tuple(_identifier(item) for item in row.get("assignees") or ()),
        tuple(_identifier(item) for item in row.get("completion_subscribers") or ()),
    )


def schedule_entry(row: dict[str, Any], expected: str) -> models.ScheduleEntry:
    summary = _text(row, "summary")
    description = row.get("description", "")
    start, end, all_day = row.get("starts_at", ""), row.get("ends_at", ""), row.get("all_day", False)
    if (
        len(summary.encode()) > 512
        or len(description.encode()) > 100000
        or calendar_instant(start, all_day) > calendar_instant(end, all_day)
    ):
        raise ValueError("invalid calendar entry")
    return models.ScheduleEntry(
        _identifier(row, expected), summary, description, start, end, all_day, row.get("status", "")
    )
