# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Decode Easemob account fields in wire order using Go's signed integer and merge rules."""

import json
import re
from typing import Any


class _Members(list[tuple[str, Any]]):
    pass


_FOLD = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZſK", "abcdefghijklmnopqrstuvwxyzsk")
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_FIELDS = {
    "token": {"access_token": "str", "expires_in": "int"},
    "envelope": {"count": "?int", "entities": "[]user"},
    "user": {
        "username": "str",
        "uuid": "str",
        "created": "int",
        "modified": "int",
        "activated": "?bool",
        "nickname": "str",
    },
}


def _invalid_number(value: str) -> None:
    raise ValueError("invalid Easemob JSON number")


def decode_provider_response(body: bytes, shape: str) -> dict[str, object]:
    """Decode the selected provider response with Go's case-insensitive JSON field matching."""
    members = json.loads(
        body.decode("utf-8", errors="replace" if shape == "token" else "strict"),
        object_pairs_hook=_Members,
        parse_constant=_invalid_number,
    )
    return _record(shape, members, {})


def _record(shape: str, value: Any, existing: dict[str, object]) -> dict[str, object]:
    if value is None:
        return existing
    if not isinstance(value, _Members):
        raise ValueError("expected Easemob object")
    schema = _FIELDS[shape]
    for key, raw in value:
        name = key.translate(_FOLD)
        field = schema.get(name)
        if field is not None:
            existing[name] = _value(field, raw, existing.get(name))
    return existing


def _value(shape: str, raw: Any, existing: object) -> object:
    if shape.startswith("?"):
        return None if raw is None else _value(shape[1:], raw, existing)
    if shape.startswith("[]"):
        if raw is None:
            return None
        if type(raw) is not list:
            raise ValueError("expected Easemob array")
        prior = existing if isinstance(existing, list) else []
        return [
            _value(shape[2:], item, prior[index] if index < len(prior) else None)
            for index, item in enumerate(raw)
        ]
    if raw is None:
        return existing if existing is not None else {"int": 0, "str": ""}.get(shape)
    if shape == "str":
        if not isinstance(raw, str):
            raise ValueError("expected Easemob text")
        return _SURROGATE.sub("\ufffd", raw)
    if shape == "bool":
        if type(raw) is not bool:
            raise ValueError("expected Easemob boolean")
        return raw
    if shape == "int":
        if type(raw) is not int or not -(1 << 63) <= raw < 1 << 63:
            raise ValueError("expected signed 64-bit integer")
        return raw
    return _record(shape, raw, existing if isinstance(existing, dict) else {})
