# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Preserve Firestore field JSON when projecting or writing a document."""

import json
import re
from typing import Any, Never

_SPACE = re.compile(r"[ \t\r\n]*")
_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[^" \t\r\n]+')
_GO_ESCAPES = {ord(char): f"\\u{ord(char):04x}" for char in "<>&\u2028\u2029"}


def _reject_constant(_: str) -> Never:
    raise ValueError("invalid JSON constant")


_DECODER = json.JSONDecoder(parse_constant=_reject_constant)


def parse(source: str | bytes) -> Any:
    """Decode provider JSON and reject non-JSON number constants."""
    return json.loads(source, parse_constant=_reject_constant)


def compact(source: str) -> str:
    """Remove whitespace outside string values without changing number spellings."""
    return "".join(_TOKEN.findall(source))


def encode_object(fields: dict[str, str]) -> str:
    """Encode sorted keys and compact field JSON as Go encodes RawMessage."""
    entries = [
        json.dumps(key, ensure_ascii=False).translate(_GO_ESCAPES)
        + ":"
        + compact(value).translate(_GO_ESCAPES)
        for key, value in sorted(fields.items())
    ]
    return "{" + ",".join(entries) + "}"


def _skip_space(source: str, position: int = 0) -> int:
    match = _SPACE.match(source, position)
    assert match is not None
    return match.end()


def raw_fields(source: str) -> dict[str, str]:
    """Return original JSON values from a validated object, or an empty null object."""
    value = parse(source)
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    result: dict[str, str] = {}
    position = _skip_space(source, _skip_space(source) + 1)
    while source[position] != "}":
        key, key_end = _DECODER.raw_decode(source, position)
        value_start = _skip_space(source, _skip_space(source, key_end) + 1)
        _, value_end = _DECODER.raw_decode(source, value_start)
        result[key] = source[value_start:value_end]
        position = _skip_space(source, value_end)
        if source[position] == "}":
            break
        position = _skip_space(source, position + 1)
    return result


def raw_items(source: str, maximum: int) -> list[str]:
    """Preserve the encoding of the values in one bounded JSON array."""
    value = parse(source)
    if value is None:
        return []
    if not isinstance(value, list) or len(value) > maximum:
        raise ValueError("invalid array")
    result: list[str] = []
    position = _skip_space(source, _skip_space(source) + 1)
    while source[position] != "]":
        _, end = _DECODER.raw_decode(source, position)
        result.append(source[position:end])
        position = _skip_space(source, end)
        if source[position] == "]":
            break
        position = _skip_space(source, position + 1)
    return result
