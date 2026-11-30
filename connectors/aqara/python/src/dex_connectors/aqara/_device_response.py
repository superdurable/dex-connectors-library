# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Decode Aqara device fields in wire order using Go's signed integer and merge rules."""

import json
import re
from typing import Any


class _Members(list[tuple[str, Any]]):
    pass


_FOLD = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZſK", "abcdefghijklmnopqrstuvwxyzsk")
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_FIELDS = {
    "envelope": {"code": "?int", "result": "result"},
    "result": {"totalcount": "int", "data": "[]device"},
    "device": {
        "did": "str", "parentdid": "str", "positionid": "str", "model": "str", "modeltype": "int",
        "state": "?int", "firmwareversion": "str", "devicename": "str", "timezone": "str",
    },
}


def _invalid_number(value: str) -> None:
    raise ValueError("invalid Aqara JSON number")


def decode_device_response(body: bytes) -> dict[str, object]:
    """Decode the device list with Go's case-insensitive JSON field matching."""
    members = json.loads(
        body.decode("utf-8", errors="replace"), object_pairs_hook=_Members, parse_constant=_invalid_number
    )
    return _record("envelope", members, {})


def _record(shape: str, value: Any, existing: dict[str, object]) -> dict[str, object]:
    if value is None:
        return existing
    if not isinstance(value, _Members):
        raise ValueError("expected Aqara object")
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
            raise ValueError("expected Aqara array")
        prior = existing if isinstance(existing, list) else []
        return [
            _value(shape[2:], item, prior[index] if index < len(prior) else None)
            for index, item in enumerate(raw)
        ]
    if raw is None:
        return existing if existing is not None else {"int": 0, "str": ""}.get(shape)
    if shape == "str":
        if not isinstance(raw, str):
            raise ValueError("expected Aqara text")
        return _SURROGATE.sub("\ufffd", raw)
    if shape == "int":
        if type(raw) is not int or not -(1 << 63) <= raw < 1 << 63:
            raise ValueError("expected signed 64-bit integer")
        return raw
    return _record(shape, raw, existing if isinstance(existing, dict) else {})
