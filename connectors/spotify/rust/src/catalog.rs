// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::models::*;
use crate::provider_fields as provider;

pub(super) fn valid_id(id: &str) -> bool {
    id.len() == 22 && id.bytes().all(|b| b.is_ascii_alphanumeric())
}
fn metadata(value: String, required: bool) -> Option<String> {
    ((!required || !value.is_empty())
        && value.len() <= 4096
        && !value.chars().any(char::is_control))
    .then_some(value)
}
fn spotify_uri(value: String) -> Option<String> {
    if !value.is_empty() && (!value.starts_with("spotify:") || value.len() > 2048) {
        return None;
    }
    metadata(value, false)
}
fn spotify_url(value: String) -> Option<String> {
    if value.is_empty() {
        return Some(value);
    }
    if value.len() > 2048 || value.chars().any(char::is_control) {
        return None;
    }
    let (scheme, rest) = value.split_once("://")?;
    let host = rest.split(['/', '?', '#']).next()?;
    let (domain, port) = host.split_once(':').unwrap_or((host, ""));
    if !scheme.eq_ignore_ascii_case("https")
        || !domain.eq_ignore_ascii_case("open.spotify.com")
        || !port.bytes().all(|b| b.is_ascii_digit())
    {
        return None;
    }
    let tail = &rest[host.len()..];
    let (before_fragment, fragment) = tail.split_once('#').unwrap_or((tail, ""));
    let (path, query) = before_fragment
        .split_once('?')
        .map_or((before_fragment, None), |(path, query)| (path, Some(query)));
    let mut url = format!("https://{host}{}", escaped_url_part(path, false)?);
    if let Some(query) = query {
        url.push('?');
        url.push_str(query);
    }
    if !fragment.is_empty() {
        url.push('#');
        url.push_str(&escaped_url_part(fragment, true)?);
    }
    Some(url)
}
fn escaped_url_part(part: &str, fragment: bool) -> Option<String> {
    const HEX: &[u8] = b"0123456789ABCDEF";
    let bytes = part.as_bytes();
    let mut decoded = Vec::with_capacity(bytes.len());
    let mut preserves_raw = true;
    let mut index = 0;
    while index < bytes.len() {
        let byte = bytes[index];
        if byte == b'%' {
            let pair = part.get(index + 1..index + 3)?;
            if !pair.bytes().all(|b| b.is_ascii_hexdigit()) {
                return None;
            }
            decoded.push(u8::from_str_radix(pair, 16).ok()?);
            index += 3;
        } else {
            preserves_raw &= byte.is_ascii_alphanumeric()
                || b"-._~!$&'()*+,;=:@/[]".contains(&byte)
                || fragment && byte == b'?';
            decoded.push(byte);
            index += 1;
        }
    }
    if preserves_raw {
        return Some(part.to_owned());
    }
    let mut result = String::new();
    for byte in decoded {
        if byte.is_ascii_alphanumeric()
            || b"-._~$&+,;=:@/".contains(&byte)
            || fragment && b"?!()*".contains(&byte)
        {
            result.push(char::from(byte));
        } else {
            result.push('%');
            result.push(char::from(HEX[usize::from(byte >> 4)]));
            result.push(char::from(HEX[usize::from(byte & 15)]));
        }
    }
    Some(result)
}
fn artists(values: Option<Vec<provider::Artist>>) -> Option<Vec<PlaylistArtist>> {
    values?
        .into_iter()
        .map(|v| {
            if !v.id.is_empty() && !valid_id(&v.id) {
                return None;
            }
            Some(PlaylistArtist {
                id: v.id,
                name: metadata(v.name, true)?,
                uri: spotify_uri(v.uri)?,
                spotify_url: spotify_url(v.external_urls.spotify)?,
            })
        })
        .collect()
}
fn playlist_album(v: provider::Album) -> Option<PlaylistAlbum> {
    if !v.id.is_empty() && !valid_id(&v.id)
        || !matches!(
            v.release_date_precision.as_str(),
            "" | "day" | "month" | "year"
        )
    {
        return None;
    }
    Some(PlaylistAlbum {
        id: v.id,
        name: metadata(v.name, true)?,
        uri: spotify_uri(v.uri)?,
        spotify_url: spotify_url(v.external_urls.spotify)?,
        artists: artists(v.artists)?,
        release_date: metadata(v.release_date, false)?,
        release_date_precision: v.release_date_precision,
    })
}
fn album(v: provider::Album) -> Option<AlbumSummary> {
    if !valid_id(&v.id) || v.total_tracks < 0 {
        return None;
    }
    let total_tracks = v.total_tracks;
    let album = playlist_album(v)?;
    Some(AlbumSummary {
        id: album.id,
        name: album.name,
        spotify_url: album.spotify_url,
        uri: album.uri,
        release_date: album.release_date,
        artists: album.artists,
        total_tracks,
    })
}
fn track(v: provider::Track) -> Option<TrackSummary> {
    if !valid_id(&v.id) || v.duration_ms < 0 {
        return None;
    }
    let album = match v.album {
        Some(v) => Some(album(v)?),
        None => None,
    };
    Some(TrackSummary {
        id: v.id,
        name: metadata(v.name, true)?,
        spotify_url: spotify_url(v.external_urls.spotify)?,
        uri: spotify_uri(v.uri)?,
        artists: artists(v.artists)?,
        duration_milliseconds: v.duration_ms,
        album,
    })
}
fn artist(v: provider::Artist) -> Option<ArtistSummary> {
    if !valid_id(&v.id) {
        return None;
    }
    Some(ArtistSummary {
        id: v.id,
        name: metadata(v.name, true)?,
        spotify_url: spotify_url(v.external_urls.spotify)?,
        uri: spotify_uri(v.uri)?,
        genres: v
            .genres
            .into_iter()
            .map(|s| metadata(s, true))
            .collect::<Option<_>>()?,
    })
}
fn playlist(v: provider::Playlist) -> Option<PlaylistSummary> {
    if !valid_id(&v.id) {
        return None;
    }
    Some(PlaylistSummary {
        id: v.id,
        name: metadata(v.name, true)?,
        spotify_url: spotify_url(v.external_urls.spotify)?,
        description: metadata(v.description, false)?,
        owner_user_id: metadata(v.owner.id, true)?,
        snapshot_id: metadata(v.snapshot_id, true)?,
        public: v.public,
    })
}
fn valid_page(limit: i64, offset: i64, total: i64, rows: usize, maximum: i64) -> bool {
    (1..=maximum).contains(&limit) && offset >= 0 && total >= 0 && rows <= limit as usize
}
pub(super) fn list_playlist_tracks(
    bytes: &[u8],
    input: &ListPlaylistTracksInput,
) -> Option<PlaylistTrackPage> {
    let page: provider::PlaylistItems = provider::decode(bytes, None)?;
    let items = page.items?;
    if !valid_page(page.limit, page.offset, page.total, items.len(), 50) {
        return None;
    }
    let mut result = PlaylistTrackPage {
        playlist_id: input.playlist_id.trim().to_owned(),
        limit: page.limit,
        offset: page.offset,
        total: page.total,
        ..Default::default()
    };
    if let Some(next) = page.next {
        if next.is_empty()
            || items.is_empty()
            || page.offset > i64::from(i32::MAX) - items.len() as i64
        {
            return None;
        }
        result.next_offset = page.offset + items.len() as i64;
    }
    for (index, item) in items.into_iter().enumerate() {
        let Some(track) = item.item.filter(|v| v.r#type == "track") else {
            result.skipped_items += 1;
            continue;
        };
        let is_local = item.is_local || track.is_local;
        if (!is_local || !track.id.is_empty()) && !valid_id(&track.id)
            || track.duration_ms < 0
            || track.track_number < 0
            || track.disc_number < 0
        {
            return None;
        }
        let user = item.added_by.map(|v| v.id).unwrap_or_default();
        if user.len() > 128
            || user.chars().any(char::is_control)
            || item.added_at.as_ref().is_some_and(|t| !t.is_go_encodable())
        {
            return None;
        }
        result.tracks.push(PlaylistTrack {
            id: track.id,
            uri: spotify_uri(track.uri)?,
            name: metadata(track.name, true)?,
            spotify_url: spotify_url(track.external_urls.spotify)?,
            position: page.offset.wrapping_add(index as i64),
            added_at: item.added_at,
            added_by_user_id: user,
            is_local,
            artists: artists(track.artists)?,
            album: playlist_album(track.album?)?,
            duration_milliseconds: track.duration_ms,
            explicit: track.explicit,
            is_playable: track.is_playable,
            disc_number: track.disc_number,
            track_number: track.track_number,
        });
    }
    Some(result)
}
pub(super) fn get_track(bytes: &[u8], input: &GetTrackInput) -> Option<TrackSummary> {
    let record = track(provider::decode(bytes, None)?)?;
    (record.id == input.track_id).then_some(record)
}
pub(super) fn get_artist(bytes: &[u8], input: &GetArtistInput) -> Option<ArtistSummary> {
    let record = artist(provider::decode(bytes, None)?)?;
    (record.id == input.artist_id).then_some(record)
}
pub(super) fn get_album(bytes: &[u8], input: &GetAlbumInput) -> Option<AlbumSummary> {
    let record = album(provider::decode(bytes, None)?)?;
    (record.id == input.album_id).then_some(record)
}
pub(super) fn get_playlist(bytes: &[u8], input: &GetPlaylistInput) -> Option<PlaylistSummary> {
    let record = playlist(provider::decode(bytes, None)?)?;
    (record.id == input.playlist_id).then_some(record)
}
pub(super) fn search_tracks(bytes: &[u8], _: &SearchTracksInput) -> Option<TrackSummaryPage> {
    let page: provider::TrackPage = provider::decode(bytes, Some("tracks"))?;
    if !valid_page(page.limit, page.offset, page.total, page.items.len(), 10) {
        return None;
    }
    let next = page.offset.wrapping_add(page.limit);
    Some(TrackSummaryPage {
        tracks: page.items.into_iter().map(track).collect::<Option<_>>()?,
        limit: page.limit,
        offset: page.offset,
        total: page.total,
        next_offset: if next < page.total { next } else { 0 },
    })
}
pub(super) fn search_artists(bytes: &[u8], _: &SearchArtistsInput) -> Option<ArtistSummaryPage> {
    let page: provider::ArtistPage = provider::decode(bytes, Some("artists"))?;
    if !valid_page(page.limit, page.offset, page.total, page.items.len(), 10) {
        return None;
    }
    let next = page.offset.wrapping_add(page.limit);
    Some(ArtistSummaryPage {
        artists: page.items.into_iter().map(artist).collect::<Option<_>>()?,
        limit: page.limit,
        offset: page.offset,
        total: page.total,
        next_offset: if next < page.total { next } else { 0 },
    })
}
pub(super) fn search_albums(bytes: &[u8], _: &SearchAlbumsInput) -> Option<AlbumSummaryPage> {
    let page: provider::AlbumPage = provider::decode(bytes, Some("albums"))?;
    if !valid_page(page.limit, page.offset, page.total, page.items.len(), 10) {
        return None;
    }
    let next = page.offset.wrapping_add(page.limit);
    Some(AlbumSummaryPage {
        albums: page.items.into_iter().map(album).collect::<Option<_>>()?,
        limit: page.limit,
        offset: page.offset,
        total: page.total,
        next_offset: if next < page.total { next } else { 0 },
    })
}
pub(super) fn search_playlists(
    bytes: &[u8],
    _: &SearchPlaylistsInput,
) -> Option<PlaylistSummaryPage> {
    let page: provider::PlaylistPage = provider::decode(bytes, Some("playlists"))?;
    if !valid_page(page.limit, page.offset, page.total, page.items.len(), 50) {
        return None;
    }
    let next = page.offset.wrapping_add(page.limit);
    Some(PlaylistSummaryPage {
        playlists: page
            .items
            .into_iter()
            .map(playlist)
            .collect::<Option<_>>()?,
        limit: page.limit,
        offset: page.offset,
        total: page.total,
        next_offset: if next < page.total { next } else { 0 },
    })
}
pub(super) fn list_album_tracks(
    bytes: &[u8],
    input: &ListAlbumTracksInput,
) -> Option<AlbumTrackPage> {
    let page: provider::TrackPage = provider::decode(bytes, None)?;
    if !valid_page(page.limit, page.offset, page.total, page.items.len(), 50) {
        return None;
    }
    let next = page.offset.wrapping_add(page.limit);
    Some(AlbumTrackPage {
        album_id: input.album_id.clone(),
        tracks: page.items.into_iter().map(track).collect::<Option<_>>()?,
        limit: page.limit,
        offset: page.offset,
        total: page.total,
        next_offset: if next < page.total { next } else { 0 },
    })
}
pub(super) fn list_user_playlists(
    bytes: &[u8],
    _: &ListUserPlaylistsInput,
) -> Option<PlaylistSummaryPage> {
    let page: provider::PlaylistPage = provider::decode(bytes, None)?;
    if !valid_page(page.limit, page.offset, page.total, page.items.len(), 50) {
        return None;
    }
    let next = page.offset.wrapping_add(page.limit);
    Some(PlaylistSummaryPage {
        playlists: page
            .items
            .into_iter()
            .map(playlist)
            .collect::<Option<_>>()?,
        limit: page.limit,
        offset: page.offset,
        total: page.total,
        next_offset: if next < page.total { next } else { 0 },
    })
}
pub(super) fn list_artist_albums(
    bytes: &[u8],
    _: &ListArtistAlbumsInput,
) -> Option<AlbumSummaryPage> {
    let page: provider::AlbumPage = provider::decode(bytes, None)?;
    if !valid_page(page.limit, page.offset, page.total, page.items.len(), 50) {
        return None;
    }
    let next = page.offset.wrapping_add(page.limit);
    Some(AlbumSummaryPage {
        albums: page.items.into_iter().map(album).collect::<Option<_>>()?,
        limit: page.limit,
        offset: page.offset,
        total: page.total,
        next_offset: if next < page.total { next } else { 0 },
    })
}

#[cfg(test)]
mod tests {
    use super::spotify_url;
    #[test]
    fn preserves_spotify_attribution_paths_and_rejects_malformed_escapes() {
        for (source, expected) in [
            (
                "HTTPS://open.spotify.com/a%2Fb",
                "https://open.spotify.com/a%2Fb",
            ),
            (
                "https://open.spotify.com/a%2Fb c[1]?q=a+b#now!",
                "https://open.spotify.com/a/b%20c%5B1%5D?q=a+b#now!",
            ),
        ] {
            assert_eq!(spotify_url(source.into()).as_deref(), Some(expected));
        }
        for source in [
            "https://open.spotify.com/%gg",
            "https://wrong.example/track/abc",
            "https://x@open.spotify.com/a",
        ] {
            assert!(spotify_url(source.into()).is_none());
        }
    }
}
