# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Decode Basecamp resource fields in wire order using Go's signed integer and merge rules."""

import json
import re
from typing import Any


class _Members(list[tuple[str, Any]]):
    pass


_FOLD = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZſK", "abcdefghijklmnopqrstuvwxyzsk")
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_FIELDS = {
    "project": {"id": "int", "name": "str"},
    "projectDetails": {"id": "int", "name": "str", "dock": "[]dock"},
    "dock": {"id": "int", "name": "str"},
    "todo": {"id": "int", "content": "str", "completed": "bool"},
    "todoDetails": {
        "id": "int",
        "content": "str",
        "completed": "bool",
        "description": "str",
        "due_on": "str",
        "starts_on": "str",
        "assignees": "[]identity",
        "completion_subscribers": "[]identity",
    },
    "identity": {"id": "int"},
    "message": {"id": "int", "title": "str", "content": "str", "status": "str"},
    "todoList": {"id": "int", "title": "str", "description": "str"},
    "enrollment": {"id": "int", "name": "str", "email_address": "str", "status": "str"},
    "person": {"id": "int", "name": "str", "email_address": "str"},
    "scheduleEntry": {
        "id": "int",
        "summary": "str",
        "description": "str",
        "starts_at": "str",
        "ends_at": "str",
        "status": "str",
        "all_day": "bool",
    },
}


def _invalid_number(value: str) -> None:
    raise ValueError("invalid Basecamp JSON number")


def resource_records(body: bytes, shape: str, page: bool) -> list[dict[str, Any]]:
    """Decode the selected provider response with Go's case-insensitive JSON field matching."""
    members = json.loads(
        body.decode("utf-8", errors="replace"),
        object_pairs_hook=_Members,
        parse_constant=_invalid_number,
    )
    if page:
        if type(members) is not list:
            raise ValueError("expected Basecamp page")
        return [_record(shape, item, {}) for item in members]
    return [_record(shape, members, {})]


def _record(shape: str, value: Any, existing: dict[str, object]) -> dict[str, object]:
    if value is None:
        return existing
    if not isinstance(value, _Members):
        raise ValueError("expected Basecamp object")
    schema = _FIELDS[shape]
    for key, raw in value:
        name = key.translate(_FOLD)
        field = schema.get(name)
        if field is not None:
            existing[name] = _value(field, raw, existing.get(name))
    return existing


def _value(shape: str, raw: Any, existing: object) -> object:
    if shape.startswith("[]"):
        if raw is None:
            return None
        if type(raw) is not list:
            raise ValueError("expected Basecamp array")
        prior = existing if isinstance(existing, list) else []
        return [
            _value(shape[2:], item, prior[index] if index < len(prior) else None)
            for index, item in enumerate(raw)
        ]
    if raw is None and shape in _FIELDS:
        return existing if isinstance(existing, dict) else {}
    if raw is None:
        return existing if existing is not None else {"int": 0, "str": ""}.get(shape)
    if shape == "str":
        if not isinstance(raw, str):
            raise ValueError("expected Basecamp text")
        return _SURROGATE.sub("\ufffd", raw)
    if shape == "bool":
        if type(raw) is not bool:
            raise ValueError("expected Basecamp boolean")
        return raw
    if shape == "int":
        if type(raw) is not int or not -(1 << 63) <= raw < 1 << 63:
            raise ValueError("expected signed 64-bit integer")
        return raw
    return _record(shape, raw, existing if isinstance(existing, dict) else {})
