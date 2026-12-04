# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from datetime import UTC, datetime
from typing import Any

from .timestamps import parse_go_datetime, validate_go_datetime

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListPlaylistTracksInput selects one bounded page of Spotify playlist tracks.
@dataclass(frozen=True, slots=True)
class ListPlaylistTracksInput:
    # PlaylistID is the 22-character Spotify playlist identifier.
    playlist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'playlistId'})
    # Market is an optional ISO 3166-1 alpha-2 country code. Spotify prefers the authorized user's country.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 50. Zero selects Spotify's default page size of 20.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based playlist item offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListPlaylistTracksInput, '__module__', 'dex_connectors.spotify.models')


# PlaylistArtist is bounded Spotify artist metadata with an attribution link.
@dataclass(frozen=True, slots=True)
class PlaylistArtist:
    # ID is the Spotify artist ID when available.
    id: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # URI is the Spotify artist URI when available.
    uri: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # SpotifyURL links back to this artist on Spotify when available.
    spotify_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'spotifyUrl', 'dex_json_omit_default': True})
    # Name is Spotify's unmodified artist name.
    name: str = ''


setattr(PlaylistArtist, '__module__', 'dex_connectors.spotify.models')


# PlaylistAlbum is bounded Spotify album metadata with an attribution link.
@dataclass(frozen=True, slots=True)
class PlaylistAlbum:
    # ID is the Spotify album ID when available.
    id: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # URI is the Spotify album URI when available.
    uri: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # SpotifyURL links back to this album on Spotify when available.
    spotify_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'spotifyUrl', 'dex_json_omit_default': True})
    # Name is Spotify's unmodified album name.
    name: str = ''
    # ReleaseDate is Spotify's year, year-month, or full release date.
    release_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'releaseDate', 'dex_json_omit_default': True})
    # ReleaseDatePrecision is year, month, or day when Spotify supplies a release date.
    release_date_precision: str = _dataclass_field(default='', metadata={'dex_json_name': 'releaseDatePrecision', 'dex_json_omit_default': True})
    # Artists are Spotify's album artists in provider order.
    artists: tuple[PlaylistArtist, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'artists', _replace_nil_slices(self.artists, 1))


PlaylistAlbum.__annotations__['artists'] = tuple[PlaylistArtist, ...] | None
PlaylistAlbum.__dataclass_fields__['artists'].type = tuple[PlaylistArtist, ...] | None
setattr(PlaylistAlbum, '__module__', 'dex_connectors.spotify.models')


# PlaylistTrack is one available Spotify track and its playlist metadata.
@dataclass(frozen=True, slots=True)
class PlaylistTrack:
    # Position is the track's zero-based position in the playlist page's current snapshot.
    position: int = 0
    # AddedAt is when Spotify reports the item was added. Old playlist items may omit it.
    added_at: datetime | None = _dataclass_field(default=None, metadata={'dex_json_name': 'addedAt', 'dex_json_omit_default': True, 'dex_json_format': 'rfc3339'})
    # AddedByUserID is the Spotify user ID that added the item, when available.
    added_by_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'addedByUserId', 'dex_json_omit_default': True})
    # IsLocal reports that the item refers to a local file instead of Spotify-hosted content.
    is_local: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isLocal'})
    # ID is the Spotify track ID. Local files may omit it.
    id: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # URI is Spotify's track or local-file URI.
    uri: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # SpotifyURL links back to this track on Spotify when one is available.
    spotify_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'spotifyUrl', 'dex_json_omit_default': True})
    # Name is Spotify's unmodified track name.
    name: str = ''
    # Artists are Spotify's track artists in provider order.
    artists: tuple[PlaylistArtist, ...] = ()
    # Album is the Spotify album on which the track appears.
    album: PlaylistAlbum = _dataclass_field(default_factory=PlaylistAlbum)
    # DurationMilliseconds is Spotify's track duration in milliseconds.
    duration_milliseconds: int = _dataclass_field(default=0, metadata={'dex_json_name': 'durationMilliseconds'})
    # Explicit reports Spotify's explicit-content classification.
    explicit: bool = False
    # IsPlayable is Spotify's market-specific playability when the API includes it.
    is_playable: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'isPlayable', 'dex_json_omit_default': True})
    # DiscNumber is the track's disc number within the album.
    disc_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'discNumber'})
    # TrackNumber is the track's number on its disc.
    track_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'trackNumber'})

    def __post_init__(self) -> None:
        if isinstance(self.added_at, str):
            object.__setattr__(self, 'added_at', parse_go_datetime(self.added_at, 'added_at'))
        elif self.added_at is not None:
            validate_go_datetime(self.added_at, 'added_at')
        object.__setattr__(self, 'artists', _replace_nil_slices(self.artists, 1))


PlaylistTrack.__annotations__['artists'] = tuple[PlaylistArtist, ...] | None
PlaylistTrack.__dataclass_fields__['artists'].type = tuple[PlaylistArtist, ...] | None
setattr(PlaylistTrack, '__module__', 'dex_connectors.spotify.models')


# PlaylistTrackPage is one bounded page of playlist tracks in Spotify order.
@dataclass(frozen=True, slots=True)
class PlaylistTrackPage:
    # PlaylistID is the requested Spotify playlist identifier.
    playlist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'playlistId'})
    # Tracks contains available track items in playlist order.
    tracks: tuple[PlaylistTrack, ...] = ()
    # SkippedItems counts unavailable or non-track items omitted from Tracks.
    skipped_items: int = _dataclass_field(default=0, metadata={'dex_json_name': 'skippedItems'})
    # Limit is Spotify's page-size value for this response.
    limit: int = 0
    # Offset is Spotify's zero-based offset for this response.
    offset: int = 0
    # Total is Spotify's current playlist item count.
    total: int = 0
    # NextOffset is the next page's zero-based offset, or zero when no page follows.
    next_offset: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tracks', _replace_nil_slices(self.tracks, 1))


PlaylistTrackPage.__annotations__['tracks'] = tuple[PlaylistTrack, ...] | None
PlaylistTrackPage.__dataclass_fields__['tracks'].type = tuple[PlaylistTrack, ...] | None
setattr(PlaylistTrackPage, '__module__', 'dex_connectors.spotify.models')


# GetTrackInput identifies one Spotify track and an optional market.
@dataclass(frozen=True, slots=True)
class GetTrackInput:
    # TrackID is the 22-character ID from a Spotify track URL.
    track_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'trackId'})
    # Market is an optional two-letter ISO country code.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(GetTrackInput, '__module__', 'dex_connectors.spotify.models')


# AlbumSummary contains album metadata and Spotify attribution links.
@dataclass(frozen=True, slots=True)
class AlbumSummary:
    # ID is the stable Spotify album identifier.
    id: str = ''
    # Name is the album title.
    name: str = ''
    # SpotifyURL links to the album on Spotify.
    spotify_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'spotifyUrl', 'dex_json_omit_default': True})
    # URI is the Spotify album URI.
    uri: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ReleaseDate is a year, year-month, or full date as reported by Spotify.
    release_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'releaseDate', 'dex_json_omit_default': True})
    # TotalTracks is the album's track count.
    total_tracks: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalTracks'})
    # Artists are the album artists in provider order.
    artists: tuple[PlaylistArtist, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'artists', _replace_nil_slices(self.artists, 1))


AlbumSummary.__annotations__['artists'] = tuple[PlaylistArtist, ...] | None
AlbumSummary.__dataclass_fields__['artists'].type = tuple[PlaylistArtist, ...] | None
setattr(AlbumSummary, '__module__', 'dex_connectors.spotify.models')


# TrackSummary is bounded Spotify track metadata without audio or artwork.
@dataclass(frozen=True, slots=True)
class TrackSummary:
    # ID is the stable Spotify track identifier.
    id: str = ''
    # Name is the track title.
    name: str = ''
    # SpotifyURL links to the track on Spotify.
    spotify_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'spotifyUrl', 'dex_json_omit_default': True})
    # URI is the Spotify track URI.
    uri: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # DurationMilliseconds is the track length in milliseconds.
    duration_milliseconds: int = _dataclass_field(default=0, metadata={'dex_json_name': 'durationMilliseconds'})
    # Artists are the track artists in provider order.
    artists: tuple[PlaylistArtist, ...] = ()
    # Album is present for full tracks and omitted for album-track listings.
    album: AlbumSummary | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'artists', _replace_nil_slices(self.artists, 1))


TrackSummary.__annotations__['artists'] = tuple[PlaylistArtist, ...] | None
TrackSummary.__dataclass_fields__['artists'].type = tuple[PlaylistArtist, ...] | None
setattr(TrackSummary, '__module__', 'dex_connectors.spotify.models')


# SearchTracksInput selects one Spotify track catalog search page.
@dataclass(frozen=True, slots=True)
class SearchTracksInput:
    # Query is nonempty search text, with no secrets.
    query: str = ''
    # Market is an optional two-letter ISO country code.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 10 in current Spotify development mode; zero uses 10.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page start.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchTracksInput, '__module__', 'dex_connectors.spotify.models')


# TrackSummaryPage is one bounded page of track summaries.
@dataclass(frozen=True, slots=True)
class TrackSummaryPage:
    # Tracks are the matching tracks in provider order.
    tracks: tuple[TrackSummary, ...] = ()
    # Limit is the page size returned by Spotify.
    limit: int = 0
    # Offset is the zero-based page start.
    offset: int = 0
    # Total is Spotify's matching track count.
    total: int = 0
    # NextOffset is the next page start, omitted at the end.
    next_offset: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tracks', _replace_nil_slices(self.tracks, 1))


TrackSummaryPage.__annotations__['tracks'] = tuple[TrackSummary, ...] | None
TrackSummaryPage.__dataclass_fields__['tracks'].type = tuple[TrackSummary, ...] | None
setattr(TrackSummaryPage, '__module__', 'dex_connectors.spotify.models')


# GetArtistInput identifies one Spotify artist.
@dataclass(frozen=True, slots=True)
class GetArtistInput:
    # ArtistID is the 22-character ID from a Spotify artist URL.
    artist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'artistId'})


setattr(GetArtistInput, '__module__', 'dex_connectors.spotify.models')


# ArtistSummary contains bounded artist metadata and a Spotify attribution link.
@dataclass(frozen=True, slots=True)
class ArtistSummary:
    # ID is the stable Spotify artist identifier.
    id: str = ''
    # Name is the artist's display name.
    name: str = ''
    # SpotifyURL links to the artist on Spotify.
    spotify_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'spotifyUrl', 'dex_json_omit_default': True})
    # URI is the Spotify artist URI.
    uri: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Genres are Spotify's genre labels, when present.
    genres: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'genres', _replace_nil_slices(self.genres, 1))


ArtistSummary.__annotations__['genres'] = tuple[str, ...] | None
ArtistSummary.__dataclass_fields__['genres'].type = tuple[str, ...] | None
setattr(ArtistSummary, '__module__', 'dex_connectors.spotify.models')


# ListArtistAlbumsInput selects one page of albums associated with an artist.
@dataclass(frozen=True, slots=True)
class ListArtistAlbumsInput:
    # ArtistID is the 22-character Spotify artist identifier.
    artist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'artistId'})
    # Market is an optional two-letter ISO country code.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # IncludeGroups optionally filters album, single, appears_on, and compilation groups.
    include_groups: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'includeGroups', 'dex_json_omit_default': True})
    # Limit is 1 through 50; zero uses 20 albums.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page start.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListArtistAlbumsInput, '__module__', 'dex_connectors.spotify.models')


# AlbumSummaryPage is one bounded page of album summaries.
@dataclass(frozen=True, slots=True)
class AlbumSummaryPage:
    # Albums are the matching albums in provider order.
    albums: tuple[AlbumSummary, ...] = ()
    # Limit is the page size returned by Spotify.
    limit: int = 0
    # Offset is the zero-based page start.
    offset: int = 0
    # Total is Spotify's matching album count.
    total: int = 0
    # NextOffset is the next page start, omitted at the end.
    next_offset: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'albums', _replace_nil_slices(self.albums, 1))


AlbumSummaryPage.__annotations__['albums'] = tuple[AlbumSummary, ...] | None
AlbumSummaryPage.__dataclass_fields__['albums'].type = tuple[AlbumSummary, ...] | None
setattr(AlbumSummaryPage, '__module__', 'dex_connectors.spotify.models')


# SearchArtistsInput selects one Spotify artist catalog search page.
@dataclass(frozen=True, slots=True)
class SearchArtistsInput:
    # Query is nonempty search text, with no secrets.
    query: str = ''
    # Market is an optional two-letter ISO country code.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 10 in current Spotify development mode; zero uses 10.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page start.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchArtistsInput, '__module__', 'dex_connectors.spotify.models')


# ArtistSummaryPage is one bounded page of artist summaries.
@dataclass(frozen=True, slots=True)
class ArtistSummaryPage:
    # Artists are the matching artists in provider order.
    artists: tuple[ArtistSummary, ...] = ()
    # Limit is the page size returned by Spotify.
    limit: int = 0
    # Offset is the zero-based page start.
    offset: int = 0
    # Total is Spotify's matching artist count.
    total: int = 0
    # NextOffset is the next page start, omitted at the end.
    next_offset: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'artists', _replace_nil_slices(self.artists, 1))


ArtistSummaryPage.__annotations__['artists'] = tuple[ArtistSummary, ...] | None
ArtistSummaryPage.__dataclass_fields__['artists'].type = tuple[ArtistSummary, ...] | None
setattr(ArtistSummaryPage, '__module__', 'dex_connectors.spotify.models')


# GetAlbumInput identifies one Spotify album and an optional market.
@dataclass(frozen=True, slots=True)
class GetAlbumInput:
    # AlbumID is the 22-character ID from a Spotify album URL.
    album_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'albumId'})
    # Market is an optional two-letter ISO country code; blank uses the authorized user's country.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(GetAlbumInput, '__module__', 'dex_connectors.spotify.models')


# ListAlbumTracksInput selects a bounded page of one album's tracks.
@dataclass(frozen=True, slots=True)
class ListAlbumTracksInput:
    # AlbumID is the 22-character Spotify album identifier.
    album_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'albumId'})
    # Market is an optional two-letter ISO country code.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 50; zero uses 20 tracks.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based start of the page.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListAlbumTracksInput, '__module__', 'dex_connectors.spotify.models')


# AlbumTrackPage is one bounded page of tracks from an album.
@dataclass(frozen=True, slots=True)
class AlbumTrackPage:
    # AlbumID identifies the requested album.
    album_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'albumId'})
    # Tracks are the available tracks in provider order.
    tracks: tuple[TrackSummary, ...] = ()
    # Limit is the page size returned by Spotify.
    limit: int = 0
    # Offset is the zero-based page start.
    offset: int = 0
    # Total is the album's total track count.
    total: int = 0
    # NextOffset is the next page start, omitted at the end.
    next_offset: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tracks', _replace_nil_slices(self.tracks, 1))


AlbumTrackPage.__annotations__['tracks'] = tuple[TrackSummary, ...] | None
AlbumTrackPage.__dataclass_fields__['tracks'].type = tuple[TrackSummary, ...] | None
setattr(AlbumTrackPage, '__module__', 'dex_connectors.spotify.models')


# SearchAlbumsInput selects one Spotify album catalog search page.
@dataclass(frozen=True, slots=True)
class SearchAlbumsInput:
    # Query is nonempty search text, with no secrets.
    query: str = ''
    # Market is an optional two-letter ISO country code.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 10 in current Spotify development mode; zero uses 10.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page start.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchAlbumsInput, '__module__', 'dex_connectors.spotify.models')


# ListUserPlaylistsInput selects one page from the authenticated user's playlists.
@dataclass(frozen=True, slots=True)
class ListUserPlaylistsInput:
    # Limit is 1 through 50; zero uses 20 playlists per page.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based starting playlist position.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListUserPlaylistsInput, '__module__', 'dex_connectors.spotify.models')


# PlaylistSummary contains bounded metadata and a link back to Spotify.
@dataclass(frozen=True, slots=True)
class PlaylistSummary:
    # ID is the stable Spotify playlist identifier.
    id: str = ''
    # Name is the playlist name.
    name: str = ''
    # Description is the playlist owner's text, when available.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # OwnerUserID identifies the playlist owner.
    owner_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'ownerUserId'})
    # SpotifyURL links to the playlist on Spotify.
    spotify_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'spotifyUrl'})
    # SnapshotID identifies the playlist version at the time of this read.
    snapshot_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'snapshotId'})
    # Public indicates profile visibility; nil means Spotify did not specify it.
    public: bool | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(PlaylistSummary, '__module__', 'dex_connectors.spotify.models')


# PlaylistSummaryPage is one bounded page of playlist metadata.
@dataclass(frozen=True, slots=True)
class PlaylistSummaryPage:
    # Playlists are the available playlists in provider order.
    playlists: tuple[PlaylistSummary, ...] = ()
    # Limit is the page size.
    limit: int = 0
    # Offset is the zero-based starting position.
    offset: int = 0
    # Total is Spotify's total matching playlist count.
    total: int = 0
    # NextOffset is the next page start, omitted at the end.
    next_offset: int = _dataclass_field(default=0, metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'playlists', _replace_nil_slices(self.playlists, 1))


PlaylistSummaryPage.__annotations__['playlists'] = tuple[PlaylistSummary, ...] | None
PlaylistSummaryPage.__dataclass_fields__['playlists'].type = tuple[PlaylistSummary, ...] | None
setattr(PlaylistSummaryPage, '__module__', 'dex_connectors.spotify.models')


# SearchPlaylistsInput selects one Spotify playlist catalog search page.
@dataclass(frozen=True, slots=True)
class SearchPlaylistsInput:
    # Query is nonempty search text; do not place secrets in it.
    query: str = ''
    # Market is an optional two-letter ISO country code; blank uses the authorized user's country.
    market: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit is 1 through 10 in current Spotify development mode; zero uses 10.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based starting playlist position.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchPlaylistsInput, '__module__', 'dex_connectors.spotify.models')


# GetPlaylistInput identifies a playlist visible to the authorized user.
@dataclass(frozen=True, slots=True)
class GetPlaylistInput:
    # PlaylistID is the 22-character Spotify playlist identifier from a Spotify playlist URL.
    playlist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'playlistId'})


setattr(GetPlaylistInput, '__module__', 'dex_connectors.spotify.models')
