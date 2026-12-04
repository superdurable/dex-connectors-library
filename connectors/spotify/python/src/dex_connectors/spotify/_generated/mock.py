# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AlbumSummary, AlbumSummaryPage, AlbumTrackPage, ArtistSummary, ArtistSummaryPage, GetAlbumInput, GetArtistInput, GetPlaylistInput, GetTrackInput, ListAlbumTracksInput, ListArtistAlbumsInput, ListPlaylistTracksInput, ListUserPlaylistsInput, PlaylistAlbum, PlaylistArtist, PlaylistSummary, PlaylistSummaryPage, PlaylistTrack, PlaylistTrackPage, SearchAlbumsInput, SearchArtistsInput, SearchPlaylistsInput, SearchTracksInput, TrackSummary, TrackSummaryPage
from .definitions import CONNECTOR_ID, ACCESS_DENIED, AUTHORIZATION_REVOKED, DEFECT, FOUND, GET_ALBUM_DEFINITION, GET_ARTIST_DEFINITION, GET_PLAYLIST_DEFINITION, GET_TRACK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ALBUM_TRACKS_DEFINITION, LIST_ARTIST_ALBUMS_DEFINITION, LIST_PLAYLIST_TRACKS_DEFINITION, LIST_USER_PLAYLISTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEARCH_ALBUMS_DEFINITION, SEARCH_ARTISTS_DEFINITION, SEARCH_PLAYLISTS_DEFINITION, SEARCH_TRACKS_DEFINITION

def list_playlist_tracks_listed(value: PlaylistTrackPage, failure: Failure | None = None) -> Case[PlaylistTrackPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_playlist_tracks_listed, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_authorization_revoked(value: PlaylistTrackPage, failure: Failure | None = None) -> Case[PlaylistTrackPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_playlist_tracks_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_access_denied(value: PlaylistTrackPage, failure: Failure | None = None) -> Case[PlaylistTrackPage]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(list_playlist_tracks_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_not_found(value: PlaylistTrackPage, failure: Failure | None = None) -> Case[PlaylistTrackPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_playlist_tracks_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_provider_rejected(value: PlaylistTrackPage, failure: Failure | None = None) -> Case[PlaylistTrackPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_playlist_tracks_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_invalid_response(value: PlaylistTrackPage, failure: Failure | None = None) -> Case[PlaylistTrackPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_playlist_tracks_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_defect(value: PlaylistTrackPage, failure: Failure | None = None) -> Case[PlaylistTrackPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_playlist_tracks_defect, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_retry(failure: Failure, after_seconds: float = 0) -> Case[PlaylistTrackPage]:
    return Case.retry(failure, after_seconds)

setattr(list_playlist_tracks_retry, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_one_available_track() -> Case[PlaylistTrackPage]:
    return Case.paged(LISTED, (PlaylistTrackPage(playlist_id='3cEYpjA9oz9GiPac4AsH4n', tracks=(PlaylistTrack(position=0, id='4iV5W9uYEdYUVa79Axb7Rh', uri='spotify:track:4iV5W9uYEdYUVa79Axb7Rh', spotify_url='https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh', name='A Song', artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),), album=PlaylistAlbum(id='1ATL5GLyefJaxhQzSPVrLX', name='An Album', artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)), duration_milliseconds=213000, explicit=False, disc_number=1, track_number=2),), skipped_items=1, limit=2, offset=0, total=5, next_offset=2), PlaylistTrackPage(playlist_id='3cEYpjA9oz9GiPac4AsH4n', tracks=(PlaylistTrack(position=2, id='7ouMYWpwJ422jRcDASZB7P', uri='spotify:track:7ouMYWpwJ422jRcDASZB7P', spotify_url='https://open.spotify.com/track/7ouMYWpwJ422jRcDASZB7P', name='Another Song', artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),), album=PlaylistAlbum(id='1ATL5GLyefJaxhQzSPVrLX', name='An Album', artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)), duration_milliseconds=213000, explicit=False, disc_number=1, track_number=3),), skipped_items=1, limit=2, offset=2, total=5, next_offset=4), PlaylistTrackPage(playlist_id='3cEYpjA9oz9GiPac4AsH4n', tracks=(PlaylistTrack(position=4, id='3n3Ppam7vgaVa1iaRUc9Lp', uri='spotify:track:3n3Ppam7vgaVa1iaRUc9Lp', spotify_url='https://open.spotify.com/track/3n3Ppam7vgaVa1iaRUc9Lp', name='Final Song', artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),), album=PlaylistAlbum(id='1ATL5GLyefJaxhQzSPVrLX', name='An Album', artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)), duration_milliseconds=213000, explicit=False, disc_number=1, track_number=4),), skipped_items=0, limit=2, offset=4, total=5)))

setattr(list_playlist_tracks_one_available_track, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_revoked_grant() -> Case[PlaylistTrackPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, PlaylistTrackPage(), Failure(FailureKind.AUTHENTICATION, CONNECTOR_ID, "listPlaylistTracks", "Spotify revoked the authorization grant."))

setattr(list_playlist_tracks_revoked_grant, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_inaccessible_playlist() -> Case[PlaylistTrackPage]:
    return Case.branch_result(ACCESS_DENIED, PlaylistTrackPage(), Failure(FailureKind.AUTHORIZATION, CONNECTOR_ID, "listPlaylistTracks", "The user cannot access this playlist."))

setattr(list_playlist_tracks_inaccessible_playlist, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_missing_playlist() -> Case[PlaylistTrackPage]:
    return Case.branch_result(NOT_FOUND, PlaylistTrackPage(), Failure(FailureKind.NOT_FOUND, CONNECTOR_ID, "listPlaylistTracks", "Spotify could not find the playlist."))

setattr(list_playlist_tracks_missing_playlist, '__module__', "dex_connectors.spotify.spotifymock")

def list_playlist_tracks_invalid_playlist_request() -> Case[PlaylistTrackPage]:
    return Case.branch_result(PROVIDER_REJECTED, PlaylistTrackPage(), Failure(FailureKind.PROVIDER_REJECTION, CONNECTOR_ID, "listPlaylistTracks", "Spotify rejected the playlist query."))

setattr(list_playlist_tracks_invalid_playlist_request, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_found(value: TrackSummary, failure: Failure | None = None) -> Case[TrackSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_track_found, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_authorization_revoked(value: TrackSummary, failure: Failure | None = None) -> Case[TrackSummary]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(get_track_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_access_denied(value: TrackSummary, failure: Failure | None = None) -> Case[TrackSummary]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(get_track_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_not_found(value: TrackSummary, failure: Failure | None = None) -> Case[TrackSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_track_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_provider_rejected(value: TrackSummary, failure: Failure | None = None) -> Case[TrackSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_track_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_invalid_response(value: TrackSummary, failure: Failure | None = None) -> Case[TrackSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_track_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_defect(value: TrackSummary, failure: Failure | None = None) -> Case[TrackSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_track_defect, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_retry(failure: Failure, after_seconds: float = 0) -> Case[TrackSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_track_retry, '__module__', "dex_connectors.spotify.spotifymock")

def get_track_sample_track() -> Case[TrackSummary]:
    return Case.branch_result(FOUND, TrackSummary(id='4iV5W9uYEdYUVa79Axb7Rh', name='A Song', spotify_url='https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh', duration_milliseconds=213000, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),), album=AlbumSummary(id='1ATL5GLyefJaxhQzSPVrLX', name='An Album', spotify_url='https://open.spotify.com/album/1ATL5GLyefJaxhQzSPVrLX', release_date='2026-08-14', total_tracks=10, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),))))

setattr(get_track_sample_track, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_listed(value: TrackSummaryPage, failure: Failure | None = None) -> Case[TrackSummaryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_tracks_listed, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_authorization_revoked(value: TrackSummaryPage, failure: Failure | None = None) -> Case[TrackSummaryPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(search_tracks_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_access_denied(value: TrackSummaryPage, failure: Failure | None = None) -> Case[TrackSummaryPage]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(search_tracks_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_not_found(value: TrackSummaryPage, failure: Failure | None = None) -> Case[TrackSummaryPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_tracks_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_provider_rejected(value: TrackSummaryPage, failure: Failure | None = None) -> Case[TrackSummaryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_tracks_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_invalid_response(value: TrackSummaryPage, failure: Failure | None = None) -> Case[TrackSummaryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_tracks_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_defect(value: TrackSummaryPage, failure: Failure | None = None) -> Case[TrackSummaryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_tracks_defect, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_retry(failure: Failure, after_seconds: float = 0) -> Case[TrackSummaryPage]:
    return Case.retry(failure, after_seconds)

setattr(search_tracks_retry, '__module__', "dex_connectors.spotify.spotifymock")

def search_tracks_sample_track_search() -> Case[TrackSummaryPage]:
    return Case.paged(LISTED, (TrackSummaryPage(tracks=(TrackSummary(id='4iV5W9uYEdYUVa79Axb7Rh', name='A Song', spotify_url='https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh', duration_milliseconds=213000, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=0, total=3, next_offset=1), TrackSummaryPage(tracks=(TrackSummary(id='7ouMYWpwJ422jRcDASZB7P', name='Another Song', spotify_url='https://open.spotify.com/track/7ouMYWpwJ422jRcDASZB7P', duration_milliseconds=180000, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=1, total=3, next_offset=2), TrackSummaryPage(tracks=(TrackSummary(id='3n3Ppam7vgaVa1iaRUc9Lp', name='Final Song', spotify_url='https://open.spotify.com/track/3n3Ppam7vgaVa1iaRUc9Lp', duration_milliseconds=200000, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=2, total=3)))

setattr(search_tracks_sample_track_search, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_found(value: ArtistSummary, failure: Failure | None = None) -> Case[ArtistSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_artist_found, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_authorization_revoked(value: ArtistSummary, failure: Failure | None = None) -> Case[ArtistSummary]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(get_artist_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_access_denied(value: ArtistSummary, failure: Failure | None = None) -> Case[ArtistSummary]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(get_artist_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_not_found(value: ArtistSummary, failure: Failure | None = None) -> Case[ArtistSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_artist_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_provider_rejected(value: ArtistSummary, failure: Failure | None = None) -> Case[ArtistSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_artist_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_invalid_response(value: ArtistSummary, failure: Failure | None = None) -> Case[ArtistSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_artist_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_defect(value: ArtistSummary, failure: Failure | None = None) -> Case[ArtistSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_artist_defect, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_retry(failure: Failure, after_seconds: float = 0) -> Case[ArtistSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_artist_retry, '__module__', "dex_connectors.spotify.spotifymock")

def get_artist_sample_artist() -> Case[ArtistSummary]:
    return Case.branch_result(FOUND, ArtistSummary(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist', spotify_url='https://open.spotify.com/artist/0OdUWJ0sBjDrqHygGUXeCF', genres=('pop',)))

setattr(get_artist_sample_artist, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_listed(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_artist_albums_listed, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_authorization_revoked(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_artist_albums_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_access_denied(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(list_artist_albums_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_not_found(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_artist_albums_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_provider_rejected(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_artist_albums_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_invalid_response(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_artist_albums_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_defect(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_artist_albums_defect, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_retry(failure: Failure, after_seconds: float = 0) -> Case[AlbumSummaryPage]:
    return Case.retry(failure, after_seconds)

setattr(list_artist_albums_retry, '__module__', "dex_connectors.spotify.spotifymock")

def list_artist_albums_sample_artist_albums() -> Case[AlbumSummaryPage]:
    return Case.paged(LISTED, (AlbumSummaryPage(albums=(AlbumSummary(id='1ATL5GLyefJaxhQzSPVrLX', name='An Album', spotify_url='https://open.spotify.com/album/1ATL5GLyefJaxhQzSPVrLX', release_date='2026-08-14', total_tracks=10, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=0, total=3, next_offset=1), AlbumSummaryPage(albums=(AlbumSummary(id='2up3OPMp9Tb4dAKM2erWXQ', name='Second Album', spotify_url='https://open.spotify.com/album/2up3OPMp9Tb4dAKM2erWXQ', release_date='2025-01-01', total_tracks=8, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=1, total=3, next_offset=2), AlbumSummaryPage(albums=(AlbumSummary(id='4aawyAB9vmqN3uQ7FjRGTy', name='Third Album', spotify_url='https://open.spotify.com/album/4aawyAB9vmqN3uQ7FjRGTy', release_date='2024-01-01', total_tracks=6, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=2, total=3)))

setattr(list_artist_albums_sample_artist_albums, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_listed(value: ArtistSummaryPage, failure: Failure | None = None) -> Case[ArtistSummaryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_artists_listed, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_authorization_revoked(value: ArtistSummaryPage, failure: Failure | None = None) -> Case[ArtistSummaryPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(search_artists_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_access_denied(value: ArtistSummaryPage, failure: Failure | None = None) -> Case[ArtistSummaryPage]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(search_artists_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_not_found(value: ArtistSummaryPage, failure: Failure | None = None) -> Case[ArtistSummaryPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_artists_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_provider_rejected(value: ArtistSummaryPage, failure: Failure | None = None) -> Case[ArtistSummaryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_artists_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_invalid_response(value: ArtistSummaryPage, failure: Failure | None = None) -> Case[ArtistSummaryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_artists_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_defect(value: ArtistSummaryPage, failure: Failure | None = None) -> Case[ArtistSummaryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_artists_defect, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_retry(failure: Failure, after_seconds: float = 0) -> Case[ArtistSummaryPage]:
    return Case.retry(failure, after_seconds)

setattr(search_artists_retry, '__module__', "dex_connectors.spotify.spotifymock")

def search_artists_sample_artist_search() -> Case[ArtistSummaryPage]:
    return Case.paged(LISTED, (ArtistSummaryPage(artists=(ArtistSummary(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist', spotify_url='https://open.spotify.com/artist/0OdUWJ0sBjDrqHygGUXeCF', genres=('pop',)),), limit=1, offset=0, total=3, next_offset=1), ArtistSummaryPage(artists=(ArtistSummary(id='3TVXtAsR1Inumwj472S9r4', name='Another Artist', spotify_url='https://open.spotify.com/artist/3TVXtAsR1Inumwj472S9r4', genres=('rock',)),), limit=1, offset=1, total=3, next_offset=2), ArtistSummaryPage(artists=(ArtistSummary(id='1Xyo4u8uXC1ZmMpatF05PJ', name='Third Artist', spotify_url='https://open.spotify.com/artist/1Xyo4u8uXC1ZmMpatF05PJ', genres=('soul',)),), limit=1, offset=2, total=3)))

setattr(search_artists_sample_artist_search, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_found(value: AlbumSummary, failure: Failure | None = None) -> Case[AlbumSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_album_found, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_authorization_revoked(value: AlbumSummary, failure: Failure | None = None) -> Case[AlbumSummary]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(get_album_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_access_denied(value: AlbumSummary, failure: Failure | None = None) -> Case[AlbumSummary]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(get_album_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_not_found(value: AlbumSummary, failure: Failure | None = None) -> Case[AlbumSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_album_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_provider_rejected(value: AlbumSummary, failure: Failure | None = None) -> Case[AlbumSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_album_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_invalid_response(value: AlbumSummary, failure: Failure | None = None) -> Case[AlbumSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_album_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_defect(value: AlbumSummary, failure: Failure | None = None) -> Case[AlbumSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_album_defect, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_retry(failure: Failure, after_seconds: float = 0) -> Case[AlbumSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_album_retry, '__module__', "dex_connectors.spotify.spotifymock")

def get_album_sample_album() -> Case[AlbumSummary]:
    return Case.branch_result(FOUND, AlbumSummary(id='1ATL5GLyefJaxhQzSPVrLX', name='An Album', spotify_url='https://open.spotify.com/album/1ATL5GLyefJaxhQzSPVrLX', release_date='2026-08-14', total_tracks=10, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)))

setattr(get_album_sample_album, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_listed(value: AlbumTrackPage, failure: Failure | None = None) -> Case[AlbumTrackPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_album_tracks_listed, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_authorization_revoked(value: AlbumTrackPage, failure: Failure | None = None) -> Case[AlbumTrackPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_album_tracks_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_access_denied(value: AlbumTrackPage, failure: Failure | None = None) -> Case[AlbumTrackPage]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(list_album_tracks_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_not_found(value: AlbumTrackPage, failure: Failure | None = None) -> Case[AlbumTrackPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_album_tracks_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_provider_rejected(value: AlbumTrackPage, failure: Failure | None = None) -> Case[AlbumTrackPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_album_tracks_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_invalid_response(value: AlbumTrackPage, failure: Failure | None = None) -> Case[AlbumTrackPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_album_tracks_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_defect(value: AlbumTrackPage, failure: Failure | None = None) -> Case[AlbumTrackPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_album_tracks_defect, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_retry(failure: Failure, after_seconds: float = 0) -> Case[AlbumTrackPage]:
    return Case.retry(failure, after_seconds)

setattr(list_album_tracks_retry, '__module__', "dex_connectors.spotify.spotifymock")

def list_album_tracks_sample_album_tracks() -> Case[AlbumTrackPage]:
    return Case.paged(LISTED, (AlbumTrackPage(album_id='1ATL5GLyefJaxhQzSPVrLX', tracks=(TrackSummary(id='4iV5W9uYEdYUVa79Axb7Rh', name='A Song', spotify_url='https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh', duration_milliseconds=213000, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=0, total=3, next_offset=1), AlbumTrackPage(album_id='1ATL5GLyefJaxhQzSPVrLX', tracks=(TrackSummary(id='7ouMYWpwJ422jRcDASZB7P', name='Another Song', spotify_url='https://open.spotify.com/track/7ouMYWpwJ422jRcDASZB7P', duration_milliseconds=180000, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=1, total=3, next_offset=2), AlbumTrackPage(album_id='1ATL5GLyefJaxhQzSPVrLX', tracks=(TrackSummary(id='3n3Ppam7vgaVa1iaRUc9Lp', name='Final Song', spotify_url='https://open.spotify.com/track/3n3Ppam7vgaVa1iaRUc9Lp', duration_milliseconds=200000, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=2, total=3)))

setattr(list_album_tracks_sample_album_tracks, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_listed(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_albums_listed, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_authorization_revoked(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(search_albums_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_access_denied(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(search_albums_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_not_found(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_albums_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_provider_rejected(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_albums_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_invalid_response(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_albums_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_defect(value: AlbumSummaryPage, failure: Failure | None = None) -> Case[AlbumSummaryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_albums_defect, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_retry(failure: Failure, after_seconds: float = 0) -> Case[AlbumSummaryPage]:
    return Case.retry(failure, after_seconds)

setattr(search_albums_retry, '__module__', "dex_connectors.spotify.spotifymock")

def search_albums_sample_album_search() -> Case[AlbumSummaryPage]:
    return Case.paged(LISTED, (AlbumSummaryPage(albums=(AlbumSummary(id='1ATL5GLyefJaxhQzSPVrLX', name='An Album', spotify_url='https://open.spotify.com/album/1ATL5GLyefJaxhQzSPVrLX', release_date='2026-08-14', total_tracks=10, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=0, total=3, next_offset=1), AlbumSummaryPage(albums=(AlbumSummary(id='2up3OPMp9Tb4dAKM2erWXQ', name='Second Album', spotify_url='https://open.spotify.com/album/2up3OPMp9Tb4dAKM2erWXQ', release_date='2025-01-01', total_tracks=8, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=1, total=3, next_offset=2), AlbumSummaryPage(albums=(AlbumSummary(id='4aawyAB9vmqN3uQ7FjRGTy', name='Third Album', spotify_url='https://open.spotify.com/album/4aawyAB9vmqN3uQ7FjRGTy', release_date='2024-01-01', total_tracks=6, artists=(PlaylistArtist(id='0OdUWJ0sBjDrqHygGUXeCF', name='An Artist'),)),), limit=1, offset=2, total=3)))

setattr(search_albums_sample_album_search, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_listed(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_user_playlists_listed, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_authorization_revoked(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(list_user_playlists_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_access_denied(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(list_user_playlists_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_not_found(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_user_playlists_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_provider_rejected(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_user_playlists_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_invalid_response(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_user_playlists_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_defect(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_user_playlists_defect, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_retry(failure: Failure, after_seconds: float = 0) -> Case[PlaylistSummaryPage]:
    return Case.retry(failure, after_seconds)

setattr(list_user_playlists_retry, '__module__', "dex_connectors.spotify.spotifymock")

def list_user_playlists_sample_user_playlists() -> Case[PlaylistSummaryPage]:
    return Case.paged(LISTED, (PlaylistSummaryPage(playlists=(PlaylistSummary(id='3cEYpjA9oz9GiPac4AsH4n', name='Example One', owner_user_id='sample-user', spotify_url='https://open.spotify.com/playlist/3cEYpjA9oz9GiPac4AsH4n', snapshot_id='sample-snapshot-1', public=True),), limit=1, offset=0, total=3, next_offset=1), PlaylistSummaryPage(playlists=(PlaylistSummary(id='4iV5W9uYEdYUVa79Axb7Rh', name='Example Two', owner_user_id='sample-user', spotify_url='https://open.spotify.com/playlist/4iV5W9uYEdYUVa79Axb7Rh', snapshot_id='sample-snapshot-2', public=True),), limit=1, offset=1, total=3, next_offset=2), PlaylistSummaryPage(playlists=(PlaylistSummary(id='7ouMYWpwJ422jRcDASZB7P', name='Example Three', owner_user_id='sample-user', spotify_url='https://open.spotify.com/playlist/7ouMYWpwJ422jRcDASZB7P', snapshot_id='sample-snapshot-3', public=True),), limit=1, offset=2, total=3)))

setattr(list_user_playlists_sample_user_playlists, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_listed(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_playlists_listed, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_authorization_revoked(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(search_playlists_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_access_denied(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(search_playlists_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_not_found(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_playlists_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_provider_rejected(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_playlists_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_invalid_response(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_playlists_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_defect(value: PlaylistSummaryPage, failure: Failure | None = None) -> Case[PlaylistSummaryPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_playlists_defect, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_retry(failure: Failure, after_seconds: float = 0) -> Case[PlaylistSummaryPage]:
    return Case.retry(failure, after_seconds)

setattr(search_playlists_retry, '__module__', "dex_connectors.spotify.spotifymock")

def search_playlists_sample_playlist_search() -> Case[PlaylistSummaryPage]:
    return Case.paged(LISTED, (PlaylistSummaryPage(playlists=(PlaylistSummary(id='3cEYpjA9oz9GiPac4AsH4n', name='Example One', owner_user_id='sample-user', spotify_url='https://open.spotify.com/playlist/3cEYpjA9oz9GiPac4AsH4n', snapshot_id='sample-snapshot-1', public=True),), limit=1, offset=0, total=3, next_offset=1), PlaylistSummaryPage(playlists=(PlaylistSummary(id='4iV5W9uYEdYUVa79Axb7Rh', name='Example Two', owner_user_id='sample-user', spotify_url='https://open.spotify.com/playlist/4iV5W9uYEdYUVa79Axb7Rh', snapshot_id='sample-snapshot-2', public=True),), limit=1, offset=1, total=3, next_offset=2), PlaylistSummaryPage(playlists=(PlaylistSummary(id='7ouMYWpwJ422jRcDASZB7P', name='Example Three', owner_user_id='sample-user', spotify_url='https://open.spotify.com/playlist/7ouMYWpwJ422jRcDASZB7P', snapshot_id='sample-snapshot-3', public=True),), limit=1, offset=2, total=3)))

setattr(search_playlists_sample_playlist_search, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_found(value: PlaylistSummary, failure: Failure | None = None) -> Case[PlaylistSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_playlist_found, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_authorization_revoked(value: PlaylistSummary, failure: Failure | None = None) -> Case[PlaylistSummary]:
    return Case.branch_result(AUTHORIZATION_REVOKED, value, failure)

setattr(get_playlist_authorization_revoked, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_access_denied(value: PlaylistSummary, failure: Failure | None = None) -> Case[PlaylistSummary]:
    return Case.branch_result(ACCESS_DENIED, value, failure)

setattr(get_playlist_access_denied, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_not_found(value: PlaylistSummary, failure: Failure | None = None) -> Case[PlaylistSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_playlist_not_found, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_provider_rejected(value: PlaylistSummary, failure: Failure | None = None) -> Case[PlaylistSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_playlist_provider_rejected, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_invalid_response(value: PlaylistSummary, failure: Failure | None = None) -> Case[PlaylistSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_playlist_invalid_response, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_defect(value: PlaylistSummary, failure: Failure | None = None) -> Case[PlaylistSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_playlist_defect, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_retry(failure: Failure, after_seconds: float = 0) -> Case[PlaylistSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_playlist_retry, '__module__', "dex_connectors.spotify.spotifymock")

def get_playlist_sample_playlist() -> Case[PlaylistSummary]:
    return Case.branch_result(FOUND, PlaylistSummary(id='3cEYpjA9oz9GiPac4AsH4n', name='Example Playlist', owner_user_id='sample-user', spotify_url='https://open.spotify.com/playlist/3cEYpjA9oz9GiPac4AsH4n', snapshot_id='sample-snapshot', public=True))

setattr(get_playlist_sample_playlist, '__module__', "dex_connectors.spotify.spotifymock")


class Mock:

    def __init__(self, connection_name: str = "spotify") -> None:
        self.list_playlist_tracks_script: Query[ListPlaylistTracksInput, PlaylistTrackPage] = Query(LIST_PLAYLIST_TRACKS_DEFINITION)
        self.list_playlist_tracks_script.default(list_playlist_tracks_one_available_track())
        self.get_track_script: Query[GetTrackInput, TrackSummary] = Query(GET_TRACK_DEFINITION)
        self.get_track_script.default(get_track_sample_track())
        self.search_tracks_script: Query[SearchTracksInput, TrackSummaryPage] = Query(SEARCH_TRACKS_DEFINITION)
        self.search_tracks_script.default(search_tracks_sample_track_search())
        self.get_artist_script: Query[GetArtistInput, ArtistSummary] = Query(GET_ARTIST_DEFINITION)
        self.get_artist_script.default(get_artist_sample_artist())
        self.list_artist_albums_script: Query[ListArtistAlbumsInput, AlbumSummaryPage] = Query(LIST_ARTIST_ALBUMS_DEFINITION)
        self.list_artist_albums_script.default(list_artist_albums_sample_artist_albums())
        self.search_artists_script: Query[SearchArtistsInput, ArtistSummaryPage] = Query(SEARCH_ARTISTS_DEFINITION)
        self.search_artists_script.default(search_artists_sample_artist_search())
        self.get_album_script: Query[GetAlbumInput, AlbumSummary] = Query(GET_ALBUM_DEFINITION)
        self.get_album_script.default(get_album_sample_album())
        self.list_album_tracks_script: Query[ListAlbumTracksInput, AlbumTrackPage] = Query(LIST_ALBUM_TRACKS_DEFINITION)
        self.list_album_tracks_script.default(list_album_tracks_sample_album_tracks())
        self.search_albums_script: Query[SearchAlbumsInput, AlbumSummaryPage] = Query(SEARCH_ALBUMS_DEFINITION)
        self.search_albums_script.default(search_albums_sample_album_search())
        self.list_user_playlists_script: Query[ListUserPlaylistsInput, PlaylistSummaryPage] = Query(LIST_USER_PLAYLISTS_DEFINITION)
        self.list_user_playlists_script.default(list_user_playlists_sample_user_playlists())
        self.search_playlists_script: Query[SearchPlaylistsInput, PlaylistSummaryPage] = Query(SEARCH_PLAYLISTS_DEFINITION)
        self.search_playlists_script.default(search_playlists_sample_playlist_search())
        self.get_playlist_script: Query[GetPlaylistInput, PlaylistSummary] = Query(GET_PLAYLIST_DEFINITION)
        self.get_playlist_script.default(get_playlist_sample_playlist())
        self._connection = new_connection_with_operations(
            list_playlist_tracks=self.list_playlist_tracks_script,
            get_track=self.get_track_script,
            search_tracks=self.search_tracks_script,
            get_artist=self.get_artist_script,
            list_artist_albums=self.list_artist_albums_script,
            search_artists=self.search_artists_script,
            get_album=self.get_album_script,
            list_album_tracks=self.list_album_tracks_script,
            search_albums=self.search_albums_script,
            list_user_playlists=self.list_user_playlists_script,
            search_playlists=self.search_playlists_script,
            get_playlist=self.get_playlist_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.spotify.spotifymock")

__all__ = [
    "Mock",
    "list_playlist_tracks_listed",
    "list_playlist_tracks_authorization_revoked",
    "list_playlist_tracks_access_denied",
    "list_playlist_tracks_not_found",
    "list_playlist_tracks_provider_rejected",
    "list_playlist_tracks_invalid_response",
    "list_playlist_tracks_defect",
    "list_playlist_tracks_retry",
    "list_playlist_tracks_one_available_track",
    "list_playlist_tracks_revoked_grant",
    "list_playlist_tracks_inaccessible_playlist",
    "list_playlist_tracks_missing_playlist",
    "list_playlist_tracks_invalid_playlist_request",
    "get_track_found",
    "get_track_authorization_revoked",
    "get_track_access_denied",
    "get_track_not_found",
    "get_track_provider_rejected",
    "get_track_invalid_response",
    "get_track_defect",
    "get_track_retry",
    "get_track_sample_track",
    "search_tracks_listed",
    "search_tracks_authorization_revoked",
    "search_tracks_access_denied",
    "search_tracks_not_found",
    "search_tracks_provider_rejected",
    "search_tracks_invalid_response",
    "search_tracks_defect",
    "search_tracks_retry",
    "search_tracks_sample_track_search",
    "get_artist_found",
    "get_artist_authorization_revoked",
    "get_artist_access_denied",
    "get_artist_not_found",
    "get_artist_provider_rejected",
    "get_artist_invalid_response",
    "get_artist_defect",
    "get_artist_retry",
    "get_artist_sample_artist",
    "list_artist_albums_listed",
    "list_artist_albums_authorization_revoked",
    "list_artist_albums_access_denied",
    "list_artist_albums_not_found",
    "list_artist_albums_provider_rejected",
    "list_artist_albums_invalid_response",
    "list_artist_albums_defect",
    "list_artist_albums_retry",
    "list_artist_albums_sample_artist_albums",
    "search_artists_listed",
    "search_artists_authorization_revoked",
    "search_artists_access_denied",
    "search_artists_not_found",
    "search_artists_provider_rejected",
    "search_artists_invalid_response",
    "search_artists_defect",
    "search_artists_retry",
    "search_artists_sample_artist_search",
    "get_album_found",
    "get_album_authorization_revoked",
    "get_album_access_denied",
    "get_album_not_found",
    "get_album_provider_rejected",
    "get_album_invalid_response",
    "get_album_defect",
    "get_album_retry",
    "get_album_sample_album",
    "list_album_tracks_listed",
    "list_album_tracks_authorization_revoked",
    "list_album_tracks_access_denied",
    "list_album_tracks_not_found",
    "list_album_tracks_provider_rejected",
    "list_album_tracks_invalid_response",
    "list_album_tracks_defect",
    "list_album_tracks_retry",
    "list_album_tracks_sample_album_tracks",
    "search_albums_listed",
    "search_albums_authorization_revoked",
    "search_albums_access_denied",
    "search_albums_not_found",
    "search_albums_provider_rejected",
    "search_albums_invalid_response",
    "search_albums_defect",
    "search_albums_retry",
    "search_albums_sample_album_search",
    "list_user_playlists_listed",
    "list_user_playlists_authorization_revoked",
    "list_user_playlists_access_denied",
    "list_user_playlists_not_found",
    "list_user_playlists_provider_rejected",
    "list_user_playlists_invalid_response",
    "list_user_playlists_defect",
    "list_user_playlists_retry",
    "list_user_playlists_sample_user_playlists",
    "search_playlists_listed",
    "search_playlists_authorization_revoked",
    "search_playlists_access_denied",
    "search_playlists_not_found",
    "search_playlists_provider_rejected",
    "search_playlists_invalid_response",
    "search_playlists_defect",
    "search_playlists_retry",
    "search_playlists_sample_playlist_search",
    "get_playlist_found",
    "get_playlist_authorization_revoked",
    "get_playlist_access_denied",
    "get_playlist_not_found",
    "get_playlist_provider_rejected",
    "get_playlist_invalid_response",
    "get_playlist_defect",
    "get_playlist_retry",
    "get_playlist_sample_playlist",
]
