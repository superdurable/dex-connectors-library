# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Spotify catalog queries for tracks, artists, albums, and playlists."""

import re
from collections.abc import Awaitable, Callable
from typing import Generic, TypeVar

import httpx
from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt
from dex_connectors.sdk.providerhttp import BodyTooLargeError, ProviderTransportError

from . import models
from ._catalog_json import decode_catalog_response
from ._generated import definitions
from ._metadata import (
    _SPOTIFY_ID,
    _array,
    _boolean,
    _external_url,
    _field_integer,
    _field_string,
    _metadata,
    _object,
    _spotify_uri,
    _string,
)
from ._metadata import (
    _album as _playlist_album,
)
from ._metadata import (
    _artist as _playlist_artist,
)

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Item = TypeVar("_Item")
_Target = tuple[str, dict[str, str]]
_Read = Callable[[Call, str, dict[str, str]], Awaitable[tuple[int, httpx.Headers, bytes]]]


class _AuthorizationUnavailable(Exception):
    pass


class _CatalogQuery(Generic[_Input, _Output]):
    def __init__(
        self,
        read: _Read,
        definition: QueryDefinition,
        success: str,
        empty: Callable[[], _Output],
        response_shape: str,
        target: Callable[[_Input], _Target],
        decode: Callable[[dict[str, object], str], _Output],
    ) -> None:
        self._read = read
        self._definition = definition
        self._success = success
        self._empty = empty
        self._response_shape = response_shape
        self._target = target
        self._decode = decode

    def definition(self) -> QueryDefinition:
        return self._definition

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        try:
            path, query = self._target(input)
        except (ValueError, TypeError, AttributeError):
            return self._branch(
                definitions.DEFECT, FailureKind.VALIDATION, "Spotify resource input is invalid"
            )
        try:
            status, headers, body = await self._read(call, path, query)
        except _AuthorizationUnavailable:
            return self._branch(
                definitions.DEFECT,
                FailureKind.AUTHENTICATION,
                "Spotify authorization is unavailable or revoked",
            )
        except BodyTooLargeError:
            return self._branch(
                definitions.INVALID_RESPONSE,
                FailureKind.RESPONSE_TOO_LARGE,
                "Spotify response exceeds the configured size limit",
            )
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return QueryAttempt.retry(self._failure(FailureKind.AVAILABILITY, "Spotify is unavailable"))
        if status == 429:
            delay = _retry_seconds(headers.get("retry-after", ""))
            return QueryAttempt.retry(
                self._failure(FailureKind.RATE_LIMIT, "Spotify rate limit was reached"), delay
            )
        if status >= 500:
            return QueryAttempt.retry(self._failure(FailureKind.AVAILABILITY, "Spotify is unavailable"))
        if status == 401:
            return self._branch(
                definitions.AUTHORIZATION_REVOKED,
                FailureKind.AUTHENTICATION,
                "Spotify authorization is invalid or revoked",
            )
        if status == 403:
            return self._branch(
                definitions.ACCESS_DENIED, FailureKind.AUTHORIZATION, "Spotify denied access to the resource"
            )
        if status == 404:
            return self._branch(
                definitions.NOT_FOUND, FailureKind.NOT_FOUND, "Spotify resource was not found"
            )
        if status != 200:
            return self._branch(
                definitions.PROVIDER_REJECTED,
                FailureKind.PROVIDER_REJECTION,
                "Spotify rejected the resource query",
            )
        try:
            record = decode_catalog_response(body, self._response_shape, search=path == "/search")
            output = self._decode(record, path)
        except (ValueError, TypeError, RecursionError):
            return self._branch(
                definitions.INVALID_RESPONSE,
                FailureKind.PROTOCOL,
                "Spotify returned invalid resource metadata",
            )
        return QueryAttempt.branch_result(self._success, output, Receipt())

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "spotify", self._definition.operation.operation_id, message)

    def _branch(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))


def _retry_seconds(header: str) -> float:
    text = header.strip()
    if not re.fullmatch(r"[+]?[0-9]{1,19}", text):
        return 60
    seconds = int(text)
    return float(seconds) if 0 < seconds < 1 << 63 else 60


def _resource_id(value: str) -> str:
    if not _SPOTIFY_ID.fullmatch(value):
        raise ValueError("invalid Spotify ID")
    return value


def _market(value: str) -> dict[str, str]:
    market = value.strip().upper()
    if not market:
        return {}
    if not re.fullmatch("[A-Z]{2}", market):
        raise ValueError("invalid Spotify market")
    return {"market": market}


def _pagination(limit: int, offset: int, maximum: int = 50) -> dict[str, str]:
    if (
        type(limit) is not int
        or type(offset) is not int
        or not 0 <= offset <= 2147483647
        or not 0 <= limit <= maximum
    ):
        raise ValueError("invalid Spotify pagination")
    return {"limit": str(limit or min(20, maximum)), "offset": str(offset)}


def _search(resource: str, text: str, market: str, limit: int, offset: int) -> _Target:
    query = text.strip()
    if not query or len(query.encode()) > 256:
        raise ValueError("invalid Spotify search query")
    _metadata(query, True)
    return "/search", {"q": query, "type": resource, **_market(market), **_pagination(limit, offset, 10)}


def _artist_albums(input: models.ListArtistAlbumsInput) -> _Target:
    query = {**_market(input.market), **_pagination(input.limit, input.offset)}
    groups = input.include_groups
    if len(set(groups)) != len(groups) or set(groups) - {"album", "single", "appears_on", "compilation"}:
        raise ValueError("invalid Spotify album groups")
    if groups:
        query["include_groups"] = ",".join(groups)
    return f"/artists/{_resource_id(input.artist_id)}/albums", query


def _album_tracks(input: models.ListAlbumTracksInput) -> _Target:
    return f"/albums/{_resource_id(input.album_id)}/tracks", {
        **_market(input.market),
        **_pagination(input.limit, input.offset),
    }


def _user_playlists(input: models.ListUserPlaylistsInput) -> _Target:
    return "/me/playlists", _pagination(input.limit, input.offset)


def _album_summary(value: dict[str, object]) -> models.AlbumSummary:
    album = _playlist_album(value)
    count = _field_integer(value, "total_tracks")
    if count < 0:
        raise ValueError("negative album track count")
    return models.AlbumSummary(
        id=_resource_id(album.id),
        name=album.name,
        spotify_url=album.spotify_url,
        uri=album.uri,
        release_date=album.release_date,
        total_tracks=count,
        artists=album.artists,
    )


def _track_summary(value: dict[str, object]) -> models.TrackSummary:
    duration = _field_integer(value, "duration_ms")
    if duration < 0:
        raise ValueError("negative track duration")
    artists = tuple(_playlist_artist(artist) for artist in _array(value.get("artists")))
    album = value.get("album")
    return models.TrackSummary(
        id=_resource_id(_field_string(value, "id")),
        name=_metadata(_field_string(value, "name"), True),
        spotify_url=_external_url(value),
        uri=_spotify_uri(_field_string(value, "uri")),
        duration_milliseconds=duration,
        artists=artists,
        album=None if album is None else _album_summary(_object(album)),
    )


def _artist_summary(value: dict[str, object]) -> models.ArtistSummary:
    artist = _playlist_artist(value)
    genres = value.get("genres")
    return models.ArtistSummary(
        id=_resource_id(artist.id),
        name=artist.name,
        spotify_url=artist.spotify_url,
        uri=artist.uri,
        genres=() if genres is None else tuple(_metadata(_string(g), True) for g in _array(genres)),
    )


def _playlist_summary(value: dict[str, object]) -> models.PlaylistSummary:
    public = value.get("public")
    return models.PlaylistSummary(
        id=_resource_id(_field_string(value, "id")),
        name=_metadata(_field_string(value, "name"), True),
        description=_metadata(_field_string(value, "description")),
        owner_user_id=_metadata(_field_string(_object(value.get("owner")), "id"), True),
        spotify_url=_external_url(value),
        snapshot_id=_metadata(_field_string(value, "snapshot_id"), True),
        public=None if public is None else _boolean(public),
    )


def _page(
    value: dict[str, object], maximum: int, convert: Callable[[dict[str, object]], _Item]
) -> tuple[tuple[_Item, ...], int, int, int, int]:
    limit, offset, total = (_field_integer(value, k) for k in ("limit", "offset", "total"))
    items = value.get("items")
    rows = [] if items is None else _array(items)
    if not 1 <= limit <= maximum or min(offset, total) < 0 or len(rows) > limit:
        raise ValueError("invalid Spotify page")
    next_offset = offset + limit
    return (
        tuple(convert(_object(row)) for row in rows),
        limit,
        offset,
        total,
        next_offset if next_offset < total else 0,
    )


def _album_track_page(value: dict[str, object], path: str) -> models.AlbumTrackPage:
    return models.AlbumTrackPage(path.split("/")[2], *_page(value, 50, _track_summary))


def _get_track(input: models.GetTrackInput) -> _Target:
    return f"/tracks/{_resource_id(input.track_id)}", _market(input.market)


def _search_tracks(input: models.SearchTracksInput) -> _Target:
    return _search("track", input.query, input.market, input.limit, input.offset)


def _track(value: dict[str, object], path: str) -> models.TrackSummary:
    result = _track_summary(value)
    if result.id != path.rsplit("/", 1)[1]:
        raise ValueError("Spotify returned a different track")
    return result


def _track_page(value: dict[str, object], path: str) -> models.TrackSummaryPage:
    return models.TrackSummaryPage(*_page(value, 10, _track_summary))


def _get_artist(input: models.GetArtistInput) -> _Target:
    return f"/artists/{_resource_id(input.artist_id)}", {}


def _search_artists(input: models.SearchArtistsInput) -> _Target:
    return _search("artist", input.query, input.market, input.limit, input.offset)


def _artist(value: dict[str, object], path: str) -> models.ArtistSummary:
    result = _artist_summary(value)
    if result.id != path.rsplit("/", 1)[1]:
        raise ValueError("Spotify returned a different artist")
    return result


def _artist_page(value: dict[str, object], path: str) -> models.ArtistSummaryPage:
    return models.ArtistSummaryPage(*_page(value, 10, _artist_summary))


def _get_album(input: models.GetAlbumInput) -> _Target:
    return f"/albums/{_resource_id(input.album_id)}", _market(input.market)


def _search_albums(input: models.SearchAlbumsInput) -> _Target:
    return _search("album", input.query, input.market, input.limit, input.offset)


def _album(value: dict[str, object], path: str) -> models.AlbumSummary:
    result = _album_summary(value)
    if result.id != path.rsplit("/", 1)[1]:
        raise ValueError("Spotify returned a different album")
    return result


def _album_page(value: dict[str, object], path: str) -> models.AlbumSummaryPage:
    return models.AlbumSummaryPage(*_page(value, 10 if path == "/search" else 50, _album_summary))


def _get_playlist(input: models.GetPlaylistInput) -> _Target:
    return f"/playlists/{_resource_id(input.playlist_id)}", {}


def _search_playlists(input: models.SearchPlaylistsInput) -> _Target:
    return _search("playlist", input.query, input.market, input.limit, input.offset)


def _playlist(value: dict[str, object], path: str) -> models.PlaylistSummary:
    result = _playlist_summary(value)
    if result.id != path.rsplit("/", 1)[1]:
        raise ValueError("Spotify returned a different playlist")
    return result


def _playlist_page(value: dict[str, object], path: str) -> models.PlaylistSummaryPage:
    return models.PlaylistSummaryPage(*_page(value, 50, _playlist_summary))
