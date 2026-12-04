# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Decode Spotify's typed catalog responses, including fields omitted from public summaries."""

import json
import re
from typing import Any

from ._metadata import _boolean, _integer, _string


class _Members(list[tuple[str, Any]]):
    pass


_FOLD = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZſK", "abcdefghijklmnopqrstuvwxyzsk")
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_ATTRIBUTION = {"id": "str", "uri": "str", "name": "str", "external_urls": "links"}
_FIELDS = {
    "links": {"spotify": "str"},
    "owner": {"id": "str"},
    "artist": {**_ATTRIBUTION, "genres": "[]str"},
    "album": {
        **_ATTRIBUTION,
        "release_date": "str",
        "release_date_precision": "str",
        "artists": "[]artist",
        "total_tracks": "int",
    },
    "track": {
        **_ATTRIBUTION,
        "type": "str",
        "artists": "[]artist",
        "album": "?album",
        "duration_ms": "int",
        "explicit": "bool",
        "is_playable": "?bool",
        "is_local": "bool",
        "disc_number": "int",
        "track_number": "int",
    },
    "playlist": {
        "id": "str",
        "name": "str",
        "description": "str",
        "owner": "owner",
        "external_urls": "links",
        "snapshot_id": "str",
        "public": "?bool",
    },
}
for _resource in ("track", "artist", "album", "playlist"):
    _FIELDS[_resource + "Page"] = {"limit": "int", "offset": "int", "total": "int", "items": "[]" + _resource}


def _invalid_number(value: str) -> None:
    raise ValueError("invalid Spotify JSON number")


def decode_catalog_response(body: bytes, resource: str, *, search: bool) -> dict[str, object]:
    """Decode a single resource or a page with Go's case-insensitive JSON field matching."""
    members = json.loads(
        body.decode("utf-8", errors="replace"), object_pairs_hook=_Members, parse_constant=_invalid_number
    )
    if search:
        wrapper = resource.removesuffix("Page") + "s"
        if not isinstance(members, _Members):
            raise ValueError("missing Spotify search results")
        for key, raw in reversed(members):
            if key.translate(_FOLD) == wrapper:
                return _record(resource, raw, {})
        raise ValueError("missing Spotify search results")
    return _record(resource, members, {})


def _record(shape: str, value: Any, existing: dict[str, object]) -> dict[str, object]:
    if value is None:
        return existing
    if not isinstance(value, _Members):
        raise ValueError("expected Spotify object")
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
            raise ValueError("expected Spotify array")
        prior = existing if isinstance(existing, list) else []
        return [
            _value(shape[2:], item, prior[index] if index < len(prior) else None)
            for index, item in enumerate(raw)
        ]
    if raw is None:
        return existing
    if shape == "str":
        return _SURROGATE.sub("\ufffd", _string(raw))
    if shape == "int":
        return _integer(raw)
    if shape == "bool":
        return _boolean(raw)
    return _record(shape, raw, existing if isinstance(existing, dict) else {})
