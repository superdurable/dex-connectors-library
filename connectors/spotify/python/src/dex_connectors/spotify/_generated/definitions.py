# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "spotify"
PROVIDER = "spotify"
LIST_PLAYLIST_TRACKS_OPERATION_ID = "listPlaylistTracks"
GET_TRACK_OPERATION_ID = "getTrack"
SEARCH_TRACKS_OPERATION_ID = "searchTracks"
GET_ARTIST_OPERATION_ID = "getArtist"
LIST_ARTIST_ALBUMS_OPERATION_ID = "listArtistAlbums"
SEARCH_ARTISTS_OPERATION_ID = "searchArtists"
GET_ALBUM_OPERATION_ID = "getAlbum"
LIST_ALBUM_TRACKS_OPERATION_ID = "listAlbumTracks"
SEARCH_ALBUMS_OPERATION_ID = "searchAlbums"
LIST_USER_PLAYLISTS_OPERATION_ID = "listUserPlaylists"
SEARCH_PLAYLISTS_OPERATION_ID = "searchPlaylists"
GET_PLAYLIST_OPERATION_ID = "getPlaylist"
ACCESS_DENIED = "accessDenied"
AUTHORIZATION_REVOKED = "authorizationRevoked"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_PLAYLIST_TRACKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PLAYLIST_TRACKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "One bounded page of playlist tracks was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "The authenticated user cannot access the playlist items.", True),
        BranchDefinition(NOT_FOUND, "The requested Spotify playlist was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the playlist query.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned an invalid or oversized playlist response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TRACK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TRACK_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The track was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied access to this track.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not find this track.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the track query.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized track metadata.", True),
        BranchDefinition(DEFECT, "The track ID, market, or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_TRACKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_TRACKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The track search page was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied the track search.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not resolve the track search.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the track search.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized track results.", True),
        BranchDefinition(DEFECT, "The query, market, page settings, or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ARTIST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ARTIST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The artist was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied access to this artist.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not find this artist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the artist query.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized artist metadata.", True),
        BranchDefinition(DEFECT, "The artist ID or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ARTIST_ALBUMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ARTIST_ALBUMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The artist album page was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied access to this artist's albums.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not find this artist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the artist album query.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized artist albums.", True),
        BranchDefinition(DEFECT, "The artist ID, market, page settings, or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_ARTISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_ARTISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The artist search page was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied the artist search.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not resolve the artist search.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the artist search.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized artist results.", True),
        BranchDefinition(DEFECT, "The query, market, page settings, or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ALBUM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ALBUM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The album was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied access to this album.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not find this album.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the album query.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized album metadata.", True),
        BranchDefinition(DEFECT, "The album ID or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ALBUM_TRACKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ALBUM_TRACKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The album track page was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied access to these album tracks.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not find this album.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the album track query.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized album tracks.", True),
        BranchDefinition(DEFECT, "The album ID, market, page settings, or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_ALBUMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_ALBUMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The album search page was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied the album search.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not resolve the album search.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the album search.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized album results.", True),
        BranchDefinition(DEFECT, "The query, market, page settings, or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_USER_PLAYLISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_USER_PLAYLISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The playlist page was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "The user cannot read this playlist collection.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not find this playlist collection.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized playlist metadata.", True),
        BranchDefinition(DEFECT, "The page settings or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_PLAYLISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_PLAYLISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The search result page was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "Spotify denied this search.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not resolve this search.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized search results.", True),
        BranchDefinition(DEFECT, "The query, page settings, or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PLAYLIST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PLAYLIST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The playlist metadata was loaded.", False),
        BranchDefinition(AUTHORIZATION_REVOKED, "The Spotify OAuth grant is invalid or revoked.", True),
        BranchDefinition(ACCESS_DENIED, "The user cannot access this playlist.", True),
        BranchDefinition(NOT_FOUND, "Spotify could not find this playlist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Spotify conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Spotify returned invalid or oversized playlist metadata.", True),
        BranchDefinition(DEFECT, "The playlist ID or local connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
