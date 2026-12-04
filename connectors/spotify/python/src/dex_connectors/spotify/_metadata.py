# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Spotify metadata and attribution links shared by catalog and playlist reads."""

import re
from urllib.parse import urlsplit

from .models import PlaylistAlbum, PlaylistArtist

_SPOTIFY_ID = re.compile(r"[A-Za-z0-9]{22}\Z")


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("expected object")
    return value


def _string(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("expected string")
    return value


def _integer(value: object) -> int:
    if type(value) is not int or not -(2**63) <= value <= 2**63 - 1:
        raise ValueError("expected integer")
    return value


def _boolean(value: object) -> bool:
    if type(value) is not bool:
        raise ValueError("expected boolean")
    return value


def _field_string(value: dict[str, object], key: str) -> str:
    item = value.get(key, "")
    return "" if item is None else _string(item)


def _field_integer(value: dict[str, object], key: str) -> int:
    item = value.get(key, 0)
    return 0 if item is None else _integer(item)


def _field_boolean(value: dict[str, object], key: str) -> bool:
    item = value.get(key, False)
    return False if item is None else _boolean(item)


def _array(value: object) -> list[object]:
    if not isinstance(value, list):
        raise ValueError("expected array")
    return value


def _metadata(value: str, required: bool = False) -> str:
    if required and not value:
        raise ValueError("missing metadata")
    if len(value.encode()) > 4096 or any(
        ord(character) < 32 or 127 <= ord(character) < 160 for character in value
    ):
        raise ValueError("invalid metadata")
    return value


def _spotify_uri(value: str) -> str:
    if value and (not value.startswith("spotify:") or len(value.encode()) > 2048):
        raise ValueError("invalid Spotify URI")
    return _metadata(value)


def _spotify_url(value: str) -> str:
    if not value:
        return value
    parsed = urlsplit(value)
    if (
        len(value.encode()) > 2048
        or parsed.scheme != "https"
        or (parsed.hostname or "").lower() != "open.spotify.com"
        or parsed.username is not None
    ):
        raise ValueError("invalid Spotify URL")
    return value


def _external_url(provider: dict[str, object]) -> str:
    external = provider.get("external_urls")
    if external is None:
        return ""
    return _spotify_url(_field_string(_object(external), "spotify"))


def _artist(provider: object) -> PlaylistArtist:
    value = _object(provider)
    artist_id = _field_string(value, "id")
    if artist_id and not _SPOTIFY_ID.fullmatch(artist_id):
        raise ValueError("invalid Spotify artist ID")
    return PlaylistArtist(
        artist_id,
        _spotify_uri(_field_string(value, "uri")),
        _external_url(value),
        _metadata(_field_string(value, "name"), True),
    )


def _album(provider: object) -> PlaylistAlbum:
    value = _object(provider)
    album_id = _field_string(value, "id")
    if album_id and not _SPOTIFY_ID.fullmatch(album_id):
        raise ValueError("invalid Spotify album ID")
    artists = tuple(_artist(artist) for artist in _array(value.get("artists")))
    precision = _field_string(value, "release_date_precision")
    if precision and precision not in ("year", "month", "day"):
        raise ValueError("invalid Spotify release date precision")
    return PlaylistAlbum(
        album_id,
        _spotify_uri(_field_string(value, "uri")),
        _external_url(value),
        _metadata(_field_string(value, "name"), True),
        _metadata(_field_string(value, "release_date")),
        precision,
        artists,
    )
