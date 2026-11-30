# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_ALBUM_DEFINITION, GET_ARTIST_DEFINITION, GET_PLAYLIST_DEFINITION, GET_TRACK_DEFINITION, LIST_ALBUM_TRACKS_DEFINITION, LIST_ARTIST_ALBUMS_DEFINITION, LIST_PLAYLIST_TRACKS_DEFINITION, LIST_USER_PLAYLISTS_DEFINITION, SEARCH_ALBUMS_DEFINITION, SEARCH_ARTISTS_DEFINITION, SEARCH_PLAYLISTS_DEFINITION, SEARCH_TRACKS_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AlbumSummary, AlbumSummaryPage, AlbumTrackPage, ArtistSummary, ArtistSummaryPage, GetAlbumInput, GetArtistInput, GetPlaylistInput, GetTrackInput, ListAlbumTracksInput, ListArtistAlbumsInput, ListPlaylistTracksInput, ListUserPlaylistsInput, PlaylistSummary, PlaylistSummaryPage, PlaylistTrackPage, SearchAlbumsInput, SearchArtistsInput, SearchPlaylistsInput, SearchTracksInput, TrackSummary, TrackSummaryPage

class Connection:

    __slots__ = ('_list_playlist_tracks', '_get_track', '_search_tracks', '_get_artist', '_list_artist_albums', '_search_artists', '_get_album', '_list_album_tracks', '_search_albums', '_list_user_playlists', '_search_playlists', '_get_playlist', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_playlist_tracks: Query[ListPlaylistTracksInput, PlaylistTrackPage],
        get_track: Query[GetTrackInput, TrackSummary],
        search_tracks: Query[SearchTracksInput, TrackSummaryPage],
        get_artist: Query[GetArtistInput, ArtistSummary],
        list_artist_albums: Query[ListArtistAlbumsInput, AlbumSummaryPage],
        search_artists: Query[SearchArtistsInput, ArtistSummaryPage],
        get_album: Query[GetAlbumInput, AlbumSummary],
        list_album_tracks: Query[ListAlbumTracksInput, AlbumTrackPage],
        search_albums: Query[SearchAlbumsInput, AlbumSummaryPage],
        list_user_playlists: Query[ListUserPlaylistsInput, PlaylistSummaryPage],
        search_playlists: Query[SearchPlaylistsInput, PlaylistSummaryPage],
        get_playlist: Query[GetPlaylistInput, PlaylistSummary],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_playlist_tracks is None or get_track is None or search_tracks is None or get_artist is None or list_artist_albums is None or search_artists is None or get_album is None or list_album_tracks is None or search_albums is None or list_user_playlists is None or search_playlists is None or get_playlist is None:
            raise ValueError("Spotify connection provider and operations are required")
        if list_playlist_tracks.definition().operation != LIST_PLAYLIST_TRACKS_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if get_track.definition().operation != GET_TRACK_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if search_tracks.definition().operation != SEARCH_TRACKS_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if get_artist.definition().operation != GET_ARTIST_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if list_artist_albums.definition().operation != LIST_ARTIST_ALBUMS_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if search_artists.definition().operation != SEARCH_ARTISTS_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if get_album.definition().operation != GET_ALBUM_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if list_album_tracks.definition().operation != LIST_ALBUM_TRACKS_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if search_albums.definition().operation != SEARCH_ALBUMS_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if list_user_playlists.definition().operation != LIST_USER_PLAYLISTS_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if search_playlists.definition().operation != SEARCH_PLAYLISTS_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        if get_playlist.definition().operation != GET_PLAYLIST_DEFINITION.operation:
            raise ValueError("Spotify connection operation identity differs")
        self.reference = reference
        self._list_playlist_tracks = list_playlist_tracks
        self._get_track = get_track
        self._search_tracks = search_tracks
        self._get_artist = get_artist
        self._list_artist_albums = list_artist_albums
        self._search_artists = search_artists
        self._get_album = get_album
        self._list_album_tracks = list_album_tracks
        self._search_albums = search_albums
        self._list_user_playlists = list_user_playlists
        self._search_playlists = search_playlists
        self._get_playlist = get_playlist
        self._client = client

    def list_playlist_tracks(self) -> Query[ListPlaylistTracksInput, PlaylistTrackPage]:
        return self._list_playlist_tracks

    def get_track(self) -> Query[GetTrackInput, TrackSummary]:
        return self._get_track

    def search_tracks(self) -> Query[SearchTracksInput, TrackSummaryPage]:
        return self._search_tracks

    def get_artist(self) -> Query[GetArtistInput, ArtistSummary]:
        return self._get_artist

    def list_artist_albums(self) -> Query[ListArtistAlbumsInput, AlbumSummaryPage]:
        return self._list_artist_albums

    def search_artists(self) -> Query[SearchArtistsInput, ArtistSummaryPage]:
        return self._search_artists

    def get_album(self) -> Query[GetAlbumInput, AlbumSummary]:
        return self._get_album

    def list_album_tracks(self) -> Query[ListAlbumTracksInput, AlbumTrackPage]:
        return self._list_album_tracks

    def search_albums(self) -> Query[SearchAlbumsInput, AlbumSummaryPage]:
        return self._search_albums

    def list_user_playlists(self) -> Query[ListUserPlaylistsInput, PlaylistSummaryPage]:
        return self._list_user_playlists

    def search_playlists(self) -> Query[SearchPlaylistsInput, PlaylistSummaryPage]:
        return self._search_playlists

    def get_playlist(self) -> Query[GetPlaylistInput, PlaylistSummary]:
        return self._get_playlist

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "spotify.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Spotify connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.spotify.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Spotify client is required")
    return Connection(reference, client.list_playlist_tracks(), client.get_track(), client.search_tracks(), client.get_artist(), client.list_artist_albums(), client.search_artists(), client.get_album(), client.list_album_tracks(), client.search_albums(), client.list_user_playlists(), client.search_playlists(), client.get_playlist(), client)

setattr(new_connection, '__module__', 'dex_connectors.spotify.connection')


def new_connection_with_operations(
    list_playlist_tracks: Query[ListPlaylistTracksInput, PlaylistTrackPage],
    get_track: Query[GetTrackInput, TrackSummary],
    search_tracks: Query[SearchTracksInput, TrackSummaryPage],
    get_artist: Query[GetArtistInput, ArtistSummary],
    list_artist_albums: Query[ListArtistAlbumsInput, AlbumSummaryPage],
    search_artists: Query[SearchArtistsInput, ArtistSummaryPage],
    get_album: Query[GetAlbumInput, AlbumSummary],
    list_album_tracks: Query[ListAlbumTracksInput, AlbumTrackPage],
    search_albums: Query[SearchAlbumsInput, AlbumSummaryPage],
    list_user_playlists: Query[ListUserPlaylistsInput, PlaylistSummaryPage],
    search_playlists: Query[SearchPlaylistsInput, PlaylistSummaryPage],
    get_playlist: Query[GetPlaylistInput, PlaylistSummary],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_playlist_tracks, get_track, search_tracks, get_artist, list_artist_albums, search_artists, get_album, list_album_tracks, search_albums, list_user_playlists, search_playlists, get_playlist)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.spotify.connection')


class CredentialMaterialError(ValueError):
    "Stored Spotify credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Spotify stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Spotify stored credential does not match the connector credential fields")
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Spotify credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Spotify credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Spotify credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Spotify credential refresh_token has an invalid type")
    if not access_token:
        raise CredentialMaterialError("Spotify credential access_token is required")
    return Credentials((oauth_client_id or ''), SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Spotify", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Spotify connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Spotify project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Spotify project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.spotify.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"endpoint", "timeout", "maxResponseBytes"}:
        raise ValueError("Spotify configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "endpoint" in value and value["endpoint"] != '':
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Spotify configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    if "timeout" in value and value["timeout"] != '':
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Spotify configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Spotify configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
