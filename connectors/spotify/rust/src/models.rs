// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::Rfc3339NanoTimestamp;
use serde::{Deserialize, Serialize};

fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// GetPlaylistInput identifies a playlist visible to the authorized user.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPlaylistInput {
    /// PlaylistID is the 22-character Spotify playlist identifier from a Spotify playlist URL.
    pub playlist_id: String,
}

/// PlaylistSummary contains bounded metadata and a link back to Spotify.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct PlaylistSummary {
    /// ID is the stable Spotify playlist identifier.
    pub id: String,
    /// Name is the playlist name.
    pub name: String,
    /// Description is the playlist owner's text, when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// OwnerUserID identifies the playlist owner.
    pub owner_user_id: String,
    /// SpotifyURL links to the playlist on Spotify.
    pub spotify_url: String,
    /// SnapshotID identifies the playlist version at the time of this read.
    pub snapshot_id: String,
    /// Public indicates profile visibility; nil means Spotify did not specify it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub public: Option<bool>,
}

/// ListUserPlaylistsInput selects one page from the authenticated user's playlists.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct ListUserPlaylistsInput {
    /// Limit is 1 through 50; zero uses 20 playlists per page.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based starting playlist position.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// SearchPlaylistsInput selects one Spotify playlist catalog search page.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchPlaylistsInput {
    /// Query is nonempty search text; do not place secrets in it.
    pub query: String,
    /// Market is an optional two-letter ISO country code; blank uses the authorized user's country.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
    /// Limit is 1 through 10 in current Spotify development mode; zero uses 10.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based starting playlist position.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// PlaylistSummaryPage is one bounded page of playlist metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct PlaylistSummaryPage {
    /// Playlists are the available playlists in provider order.
    pub playlists: Vec<PlaylistSummary>,
    /// Limit is the page size.
    pub limit: i64,
    /// Offset is the zero-based starting position.
    pub offset: i64,
    /// Total is Spotify's total matching playlist count.
    pub total: i64,
    /// NextOffset is the next page start, omitted at the end.
    #[serde(skip_serializing_if = "is_zero")]
    pub next_offset: i64,
}

/// ListPlaylistTracksInput selects one bounded page of Spotify playlist tracks.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct ListPlaylistTracksInput {
    /// PlaylistID is the 22-character Spotify playlist identifier.
    pub playlist_id: String,
    /// Market is an optional ISO 3166-1 alpha-2 country code. Spotify prefers the authorized user's country.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
    /// Limit is 1 through 50. Zero selects Spotify's default page size of 20.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based playlist item offset.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// PlaylistTrackPage is one bounded page of playlist tracks in Spotify order.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct PlaylistTrackPage {
    /// PlaylistID is the requested Spotify playlist identifier.
    pub playlist_id: String,
    /// Tracks contains available track items in playlist order.
    pub tracks: Vec<PlaylistTrack>,
    /// SkippedItems counts unavailable or non-track items omitted from Tracks.
    pub skipped_items: i64,
    /// Limit is Spotify's page-size value for this response.
    pub limit: i64,
    /// Offset is Spotify's zero-based offset for this response.
    pub offset: i64,
    /// Total is Spotify's current playlist item count.
    pub total: i64,
    /// NextOffset is the next page's zero-based offset, or zero when no page follows.
    #[serde(skip_serializing_if = "is_zero")]
    pub next_offset: i64,
}

/// PlaylistTrack is one available Spotify track and its playlist metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct PlaylistTrack {
    /// Position is the track's zero-based position in the playlist page's current snapshot.
    pub position: i64,
    /// AddedAt is when Spotify reports the item was added. Old playlist items may omit it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub added_at: Option<Rfc3339NanoTimestamp>,
    /// AddedByUserID is the Spotify user ID that added the item, when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub added_by_user_id: String,
    /// IsLocal reports that the item refers to a local file instead of Spotify-hosted content.
    pub is_local: bool,
    /// ID is the Spotify track ID. Local files may omit it.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub id: String,
    /// URI is Spotify's track or local-file URI.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub uri: String,
    /// SpotifyURL links back to this track on Spotify when one is available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub spotify_url: String,
    /// Name is Spotify's unmodified track name.
    pub name: String,
    /// Artists are Spotify's track artists in provider order.
    pub artists: Vec<PlaylistArtist>,
    /// Album is the Spotify album on which the track appears.
    pub album: PlaylistAlbum,
    /// DurationMilliseconds is Spotify's track duration in milliseconds.
    pub duration_milliseconds: i64,
    /// Explicit reports Spotify's explicit-content classification.
    pub explicit: bool,
    /// IsPlayable is Spotify's market-specific playability when the API includes it.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub is_playable: Option<bool>,
    /// DiscNumber is the track's disc number within the album.
    pub disc_number: i64,
    /// TrackNumber is the track's number on its disc.
    pub track_number: i64,
}

/// PlaylistArtist is bounded Spotify artist metadata with an attribution link.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct PlaylistArtist {
    /// ID is the Spotify artist ID when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub id: String,
    /// URI is the Spotify artist URI when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub uri: String,
    /// SpotifyURL links back to this artist on Spotify when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub spotify_url: String,
    /// Name is Spotify's unmodified artist name.
    pub name: String,
}

/// PlaylistAlbum is bounded Spotify album metadata with an attribution link.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct PlaylistAlbum {
    /// ID is the Spotify album ID when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub id: String,
    /// URI is the Spotify album URI when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub uri: String,
    /// SpotifyURL links back to this album on Spotify when available.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub spotify_url: String,
    /// Name is Spotify's unmodified album name.
    pub name: String,
    /// ReleaseDate is Spotify's year, year-month, or full release date.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub release_date: String,
    /// ReleaseDatePrecision is year, month, or day when Spotify supplies a release date.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub release_date_precision: String,
    /// Artists are Spotify's album artists in provider order.
    pub artists: Vec<PlaylistArtist>,
}

/// GetTrackInput identifies one Spotify track and an optional market.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct GetTrackInput {
    /// TrackID is the 22-character ID from a Spotify track URL.
    pub track_id: String,
    /// Market is an optional two-letter ISO country code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
}

/// SearchTracksInput selects one Spotify track catalog search page.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchTracksInput {
    /// Query is nonempty search text, with no secrets.
    pub query: String,
    /// Market is an optional two-letter ISO country code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
    /// Limit is 1 through 10 in current Spotify development mode; zero uses 10.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based page start.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// TrackSummaryPage is one bounded page of track summaries.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct TrackSummaryPage {
    /// Tracks are the matching tracks in provider order.
    pub tracks: Vec<TrackSummary>,
    /// Limit is the page size returned by Spotify.
    pub limit: i64,
    /// Offset is the zero-based page start.
    pub offset: i64,
    /// Total is Spotify's matching track count.
    pub total: i64,
    /// NextOffset is the next page start, omitted at the end.
    #[serde(skip_serializing_if = "is_zero")]
    pub next_offset: i64,
}

/// GetAlbumInput identifies one Spotify album and an optional market.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct GetAlbumInput {
    /// AlbumID is the 22-character ID from a Spotify album URL.
    pub album_id: String,
    /// Market is an optional two-letter ISO country code; blank uses the authorized user's country.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
}

/// AlbumSummary contains album metadata and Spotify attribution links.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct AlbumSummary {
    /// ID is the stable Spotify album identifier.
    pub id: String,
    /// Name is the album title.
    pub name: String,
    /// SpotifyURL links to the album on Spotify.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub spotify_url: String,
    /// URI is the Spotify album URI.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub uri: String,
    /// ReleaseDate is a year, year-month, or full date as reported by Spotify.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub release_date: String,
    /// TotalTracks is the album's track count.
    pub total_tracks: i64,
    /// Artists are the album artists in provider order.
    pub artists: Vec<PlaylistArtist>,
}

/// ListAlbumTracksInput selects a bounded page of one album's tracks.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct ListAlbumTracksInput {
    /// AlbumID is the 22-character Spotify album identifier.
    pub album_id: String,
    /// Market is an optional two-letter ISO country code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
    /// Limit is 1 through 50; zero uses 20 tracks.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based start of the page.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// TrackSummary is bounded Spotify track metadata without audio or artwork.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct TrackSummary {
    /// ID is the stable Spotify track identifier.
    pub id: String,
    /// Name is the track title.
    pub name: String,
    /// SpotifyURL links to the track on Spotify.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub spotify_url: String,
    /// URI is the Spotify track URI.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub uri: String,
    /// DurationMilliseconds is the track length in milliseconds.
    pub duration_milliseconds: i64,
    /// Artists are the track artists in provider order.
    pub artists: Vec<PlaylistArtist>,
    /// Album is present for full tracks and omitted for album-track listings.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub album: Option<AlbumSummary>,
}

/// AlbumTrackPage is one bounded page of tracks from an album.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct AlbumTrackPage {
    /// AlbumID identifies the requested album.
    pub album_id: String,
    /// Tracks are the available tracks in provider order.
    pub tracks: Vec<TrackSummary>,
    /// Limit is the page size returned by Spotify.
    pub limit: i64,
    /// Offset is the zero-based page start.
    pub offset: i64,
    /// Total is the album's total track count.
    pub total: i64,
    /// NextOffset is the next page start, omitted at the end.
    #[serde(skip_serializing_if = "is_zero")]
    pub next_offset: i64,
}

/// SearchAlbumsInput selects one Spotify album catalog search page.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchAlbumsInput {
    /// Query is nonempty search text, with no secrets.
    pub query: String,
    /// Market is an optional two-letter ISO country code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
    /// Limit is 1 through 10 in current Spotify development mode; zero uses 10.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based page start.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// AlbumSummaryPage is one bounded page of album summaries.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct AlbumSummaryPage {
    /// Albums are the matching albums in provider order.
    pub albums: Vec<AlbumSummary>,
    /// Limit is the page size returned by Spotify.
    pub limit: i64,
    /// Offset is the zero-based page start.
    pub offset: i64,
    /// Total is Spotify's matching album count.
    pub total: i64,
    /// NextOffset is the next page start, omitted at the end.
    #[serde(skip_serializing_if = "is_zero")]
    pub next_offset: i64,
}

/// GetArtistInput identifies one Spotify artist.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct GetArtistInput {
    /// ArtistID is the 22-character ID from a Spotify artist URL.
    pub artist_id: String,
}

/// ArtistSummary contains bounded artist metadata and a Spotify attribution link.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct ArtistSummary {
    /// ID is the stable Spotify artist identifier.
    pub id: String,
    /// Name is the artist's display name.
    pub name: String,
    /// SpotifyURL links to the artist on Spotify.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub spotify_url: String,
    /// URI is the Spotify artist URI.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub uri: String,
    /// Genres are Spotify's genre labels, when present.
    pub genres: Vec<String>,
}

/// ListArtistAlbumsInput selects one page of albums associated with an artist.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct ListArtistAlbumsInput {
    /// ArtistID is the 22-character Spotify artist identifier.
    pub artist_id: String,
    /// Market is an optional two-letter ISO country code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
    /// IncludeGroups optionally filters album, single, appears_on, and compilation groups.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub include_groups: Vec<String>,
    /// Limit is 1 through 50; zero uses 20 albums.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based page start.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// SearchArtistsInput selects one Spotify artist catalog search page.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchArtistsInput {
    /// Query is nonempty search text, with no secrets.
    pub query: String,
    /// Market is an optional two-letter ISO country code.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub market: String,
    /// Limit is 1 through 10 in current Spotify development mode; zero uses 10.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based page start.
    #[serde(skip_serializing_if = "is_zero")]
    pub offset: i64,
}

/// ArtistSummaryPage is one bounded page of artist summaries.
#[derive(Clone, Debug, Default, Serialize, Deserialize, PartialEq)]
#[serde(default, rename_all = "camelCase")]
pub struct ArtistSummaryPage {
    /// Artists are the matching artists in provider order.
    pub artists: Vec<ArtistSummary>,
    /// Limit is the page size returned by Spotify.
    pub limit: i64,
    /// Offset is the zero-based page start.
    pub offset: i64,
    /// Total is Spotify's matching artist count.
    pub total: i64,
    /// NextOffset is the next page start, omitted at the end.
    #[serde(skip_serializing_if = "is_zero")]
    pub next_offset: i64,
}
