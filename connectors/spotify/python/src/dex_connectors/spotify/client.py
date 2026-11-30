# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bind Spotify catalog and playlist Queries to a shared OAuth transport."""

import ipaddress
import json
import re
from datetime import UTC, datetime
from urllib.parse import urlencode, urlsplit

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    Query,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
)

from . import catalog, models
from ._generated import definitions
from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    ACCESS_DENIED,
    AUTHORIZATION_REVOKED,
    DEFECT,
    INVALID_RESPONSE,
    LIST_PLAYLIST_TRACKS_DEFINITION,
    LISTED,
    NOT_FOUND,
    PROVIDER_REJECTED,
)
from ._generated.timestamps import parse_go_datetime
from ._metadata import (
    _SPOTIFY_ID,
    _album,
    _array,
    _artist,
    _boolean,
    _external_url,
    _field_boolean,
    _field_integer,
    _field_string,
    _metadata,
    _object,
    _spotify_uri,
    _string,
)
from .models import ListPlaylistTracksInput, PlaylistTrack, PlaylistTrackPage


def _encode_query(values: dict[str, str]) -> str:
    """Match Go url.Values.Encode for sorted query pairs."""
    return urlencode(sorted(values.items()))


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "spotify", "listPlaylistTracks", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[PlaylistTrackPage]:
    return QueryAttempt.branch_result(branch, PlaylistTrackPage(), Receipt(), _failure(kind, message))


def _is_loopback(host: str | None) -> bool:
    if host is None:
        return False
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


class Client:
    """Send bounded Spotify catalog and playlist requests with a call-time credential source.

    The client takes ownership of an injected HTTP client and closes it in
    ``aclose``. The generated project connection shares this transport with
    its OAuth refresh driver.
    """

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Spotify configuration and credentials are required")
        config = Config(
            config.endpoint or Config().endpoint,
            config.timeout_seconds or Config().timeout_seconds,
            config.max_response_bytes or Config().max_response_bytes,
        )
        endpoint = urlsplit(config.endpoint)
        if (
            not endpoint.scheme
            or not endpoint.hostname
            or (endpoint.scheme != "https" and not _is_loopback(endpoint.hostname))
        ):
            raise ValueError("Spotify endpoint must be HTTPS or loopback")
        if (
            endpoint.username is not None
            or endpoint.password is not None
            or endpoint.query
            or endpoint.fragment
        ):
            raise ValueError("Spotify endpoint cannot contain user info, query, or fragment")
        if config.timeout_seconds <= 0 or config.max_response_bytes <= 0:
            raise ValueError("Spotify timeout and maxResponseBytes must be positive")
        self.config = config
        self.endpoint = config.endpoint.rstrip("/")
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)

    def list_playlist_tracks(self) -> "ListPlaylistTracksOperation":
        """Return the playlist Query bound to this client."""
        return ListPlaylistTracksOperation(self)

    def get_track(self) -> Query[models.GetTrackInput, models.TrackSummary]:
        """Bind the getTrack Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.GET_TRACK_DEFINITION,
            definitions.FOUND,
            models.TrackSummary,
            "track",
            catalog._get_track,
            catalog._track,
        )

    def search_tracks(self) -> Query[models.SearchTracksInput, models.TrackSummaryPage]:
        """Bind the searchTracks Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.SEARCH_TRACKS_DEFINITION,
            definitions.LISTED,
            models.TrackSummaryPage,
            "trackPage",
            catalog._search_tracks,
            catalog._track_page,
        )

    def get_artist(self) -> Query[models.GetArtistInput, models.ArtistSummary]:
        """Bind the getArtist Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.GET_ARTIST_DEFINITION,
            definitions.FOUND,
            models.ArtistSummary,
            "artist",
            catalog._get_artist,
            catalog._artist,
        )

    def search_artists(self) -> Query[models.SearchArtistsInput, models.ArtistSummaryPage]:
        """Bind the searchArtists Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.SEARCH_ARTISTS_DEFINITION,
            definitions.LISTED,
            models.ArtistSummaryPage,
            "artistPage",
            catalog._search_artists,
            catalog._artist_page,
        )

    def get_album(self) -> Query[models.GetAlbumInput, models.AlbumSummary]:
        """Bind the getAlbum Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.GET_ALBUM_DEFINITION,
            definitions.FOUND,
            models.AlbumSummary,
            "album",
            catalog._get_album,
            catalog._album,
        )

    def search_albums(self) -> Query[models.SearchAlbumsInput, models.AlbumSummaryPage]:
        """Bind the searchAlbums Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.SEARCH_ALBUMS_DEFINITION,
            definitions.LISTED,
            models.AlbumSummaryPage,
            "albumPage",
            catalog._search_albums,
            catalog._album_page,
        )

    def get_playlist(self) -> Query[models.GetPlaylistInput, models.PlaylistSummary]:
        """Bind the getPlaylist Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.GET_PLAYLIST_DEFINITION,
            definitions.FOUND,
            models.PlaylistSummary,
            "playlist",
            catalog._get_playlist,
            catalog._playlist,
        )

    def search_playlists(self) -> Query[models.SearchPlaylistsInput, models.PlaylistSummaryPage]:
        """Bind the searchPlaylists Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.SEARCH_PLAYLISTS_DEFINITION,
            definitions.LISTED,
            models.PlaylistSummaryPage,
            "playlistPage",
            catalog._search_playlists,
            catalog._playlist_page,
        )

    def list_artist_albums(self) -> Query[models.ListArtistAlbumsInput, models.AlbumSummaryPage]:
        """Bind the listArtistAlbums Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.LIST_ARTIST_ALBUMS_DEFINITION,
            definitions.LISTED,
            models.AlbumSummaryPage,
            "albumPage",
            catalog._artist_albums,
            catalog._album_page,
        )

    def list_album_tracks(self) -> Query[models.ListAlbumTracksInput, models.AlbumTrackPage]:
        """Bind the listAlbumTracks Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.LIST_ALBUM_TRACKS_DEFINITION,
            definitions.LISTED,
            models.AlbumTrackPage,
            "trackPage",
            catalog._album_tracks,
            catalog._album_track_page,
        )

    def list_user_playlists(self) -> Query[models.ListUserPlaylistsInput, models.PlaylistSummaryPage]:
        """Bind the listUserPlaylists Spotify catalog Query to this client."""
        return catalog._CatalogQuery(
            self._read,
            definitions.LIST_USER_PLAYLISTS_DEFINITION,
            definitions.LISTED,
            models.PlaylistSummaryPage,
            "playlistPage",
            catalog._user_playlists,
            catalog._playlist_page,
        )

    async def _read(self, call: Call, path: str, query: dict[str, str]) -> tuple[int, httpx.Headers, bytes]:
        try:
            credentials = await self.credentials.resolve(call)
            if not isinstance(credentials, Credentials) or not credentials.access_token.reveal():
                raise ValueError("missing Spotify access token")
        except Exception as error:
            raise catalog._AuthorizationUnavailable from error
        target = self.endpoint + path
        if query:
            target += "?" + _encode_query(query)
        for attempt in range(2):
            request = self.http_client.build_request(
                "GET",
                target,
                headers={
                    "Accept": "application/json",
                    "Authorization": f"Bearer {credentials.access_token.reveal()}",
                    "User-Agent": "superdurable-dex-spotify-connector/0.1",
                },
                timeout=self.config.timeout_seconds,
            )
            response, _ = await send_traced(self.http_client, request)
            body = await read_bounded_body(response, self.config.max_response_bytes)
            if (
                response.status_code == 401
                and attempt == 0
                and hasattr(self.credentials, "resolve_after_rejection")
            ):
                try:
                    credentials = await self.credentials.resolve_after_rejection(call)
                    if credentials.access_token.reveal():
                        continue
                except Exception:
                    pass
            return response.status_code, response.headers, body
        raise AssertionError("Spotify request did not return a response")

    async def aclose(self) -> None:
        """Close the provider and OAuth transport after Worker shutdown."""
        await self.http_client.aclose()


class ListPlaylistTracksOperation:
    """List one Spotify playlist page per Dex Execute attempt."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Spotify client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Spotify operation contract."""
        return LIST_PLAYLIST_TRACKS_DEFINITION

    async def invoke(self, call: Call, input: ListPlaylistTracksInput) -> QueryAttempt[PlaylistTrackPage]:
        """Validate input, resolve OAuth credentials, and classify the provider response."""
        try:
            playlist_id, market, limit, offset = _validate_input(input)
        except ValueError as error:
            return _branch(DEFECT, FailureKind.VALIDATION, str(error))
        query_values = {"limit": str(limit), "offset": str(offset)}
        if market:
            query_values["market"] = market
        try:
            status, headers, body = await self.client._read(
                call, f"/playlists/{playlist_id}/items", query_values
            )
        except catalog._AuthorizationUnavailable:
            return _branch(
                DEFECT, FailureKind.AUTHENTICATION, "Spotify authorization is unavailable or revoked"
            )
        except BodyTooLargeError:
            return _branch(
                INVALID_RESPONSE,
                FailureKind.RESPONSE_TOO_LARGE,
                "Spotify playlist response exceeds the configured size limit",
            )
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return QueryAttempt.retry(_failure(FailureKind.AVAILABILITY, "Spotify is unavailable"))
        if status == 429:
            delay = _retry_after(headers)
            return QueryAttempt.retry(
                _failure(FailureKind.RATE_LIMIT, "Spotify rate limit was reached"), delay
            )
        if status >= 500:
            return QueryAttempt.retry(_failure(FailureKind.AVAILABILITY, "Spotify is unavailable"))
        if status == 401:
            return _branch(
                AUTHORIZATION_REVOKED,
                FailureKind.AUTHENTICATION,
                "Spotify authorization is invalid or revoked",
            )
        if status == 403:
            return _branch(
                ACCESS_DENIED, FailureKind.AUTHORIZATION, "Spotify denied access to the playlist items"
            )
        if status == 404:
            return _branch(NOT_FOUND, FailureKind.NOT_FOUND, "Spotify playlist was not found")
        if not 200 <= status < 300:
            return _branch(
                PROVIDER_REJECTED, FailureKind.PROVIDER_REJECTION, "Spotify rejected the playlist query"
            )
        try:
            page = _decode_page(body, playlist_id)
        except (ValueError, KeyError, TypeError):
            return _branch(
                INVALID_RESPONSE, FailureKind.PROTOCOL, "Spotify returned an invalid playlist response"
            )
        return QueryAttempt.branch_result(LISTED, page, Receipt())


def _validate_input(input: ListPlaylistTracksInput) -> tuple[str, str, int, int]:
    if not isinstance(input, ListPlaylistTracksInput):
        raise ValueError("playlist input is required")
    playlist_id = input.playlist_id.strip()
    market = input.market.strip().upper()
    limit = input.limit or 20
    if not _SPOTIFY_ID.fullmatch(playlist_id):
        raise ValueError("playlist ID must be a 22-character Spotify ID")
    if market and not re.fullmatch(r"[A-Z]{2}", market):
        raise ValueError("market must be an ISO 3166-1 alpha-2 country code")
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    if type(input.offset) is not int or not 0 <= input.offset <= 2147483647:
        raise ValueError("offset must be between 0 and 2147483647")
    return playlist_id, market, limit, input.offset


def _retry_after(headers: httpx.Headers) -> float:
    return parse_retry_after(headers.get("Retry-After", ""), datetime.now(UTC)) or 60.0


def _track(provider: object, item: dict[str, object], position: int) -> PlaylistTrack:
    value = _object(provider)
    is_local = _field_boolean(item, "is_local") or _field_boolean(value, "is_local")
    track_id = _field_string(value, "id")
    if track_id and not _SPOTIFY_ID.fullmatch(track_id) or not is_local and not track_id:
        raise ValueError("invalid Spotify track ID")
    duration = _field_integer(value, "duration_ms")
    disc = _field_integer(value, "disc_number")
    number = _field_integer(value, "track_number")
    if min(duration, disc, number) < 0:
        raise ValueError("invalid Spotify track fields")
    artists = tuple(_artist(artist) for artist in _array(value.get("artists")))
    album = _album(value.get("album"))
    user = item.get("added_by")
    user_id = _field_string(_object(user), "id") if user is not None else ""
    if len(user_id.encode()) > 128 or any(ord(character) < 32 for character in user_id):
        raise ValueError("invalid Spotify user ID")
    added = item.get("added_at")
    added_at = None
    if added is not None:
        text = _string(added)
        added_at = parse_go_datetime(text, "added_at")
    playable = value.get("is_playable")
    if playable is not None:
        playable = _boolean(playable)
    return PlaylistTrack(
        position,
        added_at,
        user_id,
        is_local,
        track_id,
        _spotify_uri(_field_string(value, "uri")),
        _external_url(value),
        _metadata(_field_string(value, "name"), True),
        artists,
        album,
        duration,
        _field_boolean(value, "explicit"),
        playable,
        disc,
        number,
    )


def _decode_page(body: bytes, playlist_id: str) -> PlaylistTrackPage:
    provider = _object(json.loads(body, parse_constant=_reject_nonfinite))
    limit = _field_integer(provider, "limit")
    offset = _field_integer(provider, "offset")
    total = _field_integer(provider, "total")
    items = _array(provider.get("items"))
    if not 1 <= limit <= 50 or offset < 0 or total < 0 or len(items) > limit:
        raise ValueError("invalid Spotify playlist page")
    tracks = []
    skipped = 0
    for index, raw_item in enumerate(items):
        item = _object(raw_item)
        track = item.get("item")
        if track is None or _field_string(_object(track), "type") != "track":
            skipped += 1
            continue
        tracks.append(_track(track, item, offset + index))
    next_page = provider.get("next")
    next_offset = 0
    if next_page is not None:
        if not _string(next_page) or not items or offset > 2147483647 - len(items):
            raise ValueError("invalid Spotify next page")
        next_offset = offset + len(items)
    return PlaylistTrackPage(playlist_id, tuple(tracks), skipped, limit, offset, total, next_offset)


def _reject_nonfinite(value: str) -> object:
    raise ValueError("Spotify returned a non-finite JSON number")
