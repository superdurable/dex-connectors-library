// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::catalog::valid_id;
use crate::models::*;
use dex_connectors_sdk::providerhttp::encode_query_values;
use std::collections::{BTreeMap, BTreeSet};

type Parameters = BTreeMap<String, Vec<String>>;

fn id(id: &str) -> Option<&str> {
    valid_id(id).then_some(id)
}
fn market(value: &str) -> Option<Parameters> {
    let mut query = Parameters::new();
    let mut code = String::new();
    for ch in value.trim().chars() {
        let mut upper = ch.to_uppercase();
        let first = upper.next()?;
        code.push(if upper.next().is_none() { first } else { ch });
    }
    if !code.is_empty() {
        if code.len() != 2 || !code.bytes().all(|v| v.is_ascii_uppercase()) {
            return None;
        }
        query.insert("market".into(), vec![code]);
    }
    Some(query)
}
fn page(value: &str, limit: i64, offset: i64, maximum: i64) -> Option<Parameters> {
    if !(0..=maximum).contains(&limit) || !(0..=i64::from(i32::MAX)).contains(&offset) {
        return None;
    }
    let mut query = market(value)?;
    query.insert(
        "limit".into(),
        vec![if limit == 0 { maximum.min(20) } else { limit }.to_string()],
    );
    query.insert("offset".into(), vec![offset.to_string()]);
    Some(query)
}
fn target(path: String, query: Parameters) -> String {
    if query.is_empty() {
        path
    } else {
        format!("{path}?{}", encode_query_values(&query))
    }
}
fn search(kind: &str, query: &str, market: &str, limit: i64, offset: i64) -> Option<String> {
    let text = query.trim();
    if text.is_empty() || text.len() > 256 || text.chars().any(char::is_control) {
        return None;
    }
    let mut params = page(market, limit, offset, 10)?;
    params.insert("q".into(), vec![text.to_owned()]);
    params.insert("type".into(), vec![kind.to_owned()]);
    Some(target("/search".into(), params))
}
pub(super) fn get_track(input: &GetTrackInput) -> Option<String> {
    Some(target(
        format!("/tracks/{}", id(&input.track_id)?),
        market(&input.market)?,
    ))
}
pub(super) fn search_tracks(input: &SearchTracksInput) -> Option<String> {
    search(
        "track",
        &input.query,
        &input.market,
        input.limit,
        input.offset,
    )
}
pub(super) fn get_artist(input: &GetArtistInput) -> Option<String> {
    Some(format!("/artists/{}", id(&input.artist_id)?))
}
pub(super) fn list_artist_albums(input: &ListArtistAlbumsInput) -> Option<String> {
    let mut params = page(&input.market, input.limit, input.offset, 50)?;
    let mut seen = BTreeSet::new();
    for group in &input.include_groups {
        if !matches!(
            group.as_str(),
            "album" | "single" | "appears_on" | "compilation"
        ) || !seen.insert(group)
        {
            return None;
        }
    }
    if !seen.is_empty() {
        params.insert(
            "include_groups".into(),
            vec![input.include_groups.join(",")],
        );
    }
    Some(target(
        format!("/artists/{}/albums", id(&input.artist_id)?),
        params,
    ))
}
pub(super) fn search_artists(input: &SearchArtistsInput) -> Option<String> {
    search(
        "artist",
        &input.query,
        &input.market,
        input.limit,
        input.offset,
    )
}
pub(super) fn get_album(input: &GetAlbumInput) -> Option<String> {
    Some(target(
        format!("/albums/{}", id(&input.album_id)?),
        market(&input.market)?,
    ))
}
pub(super) fn list_album_tracks(input: &ListAlbumTracksInput) -> Option<String> {
    Some(target(
        format!("/albums/{}/tracks", id(&input.album_id)?),
        page(&input.market, input.limit, input.offset, 50)?,
    ))
}
pub(super) fn search_albums(input: &SearchAlbumsInput) -> Option<String> {
    search(
        "album",
        &input.query,
        &input.market,
        input.limit,
        input.offset,
    )
}
pub(super) fn list_user_playlists(input: &ListUserPlaylistsInput) -> Option<String> {
    Some(target(
        "/me/playlists".into(),
        page("", input.limit, input.offset, 50)?,
    ))
}
pub(super) fn search_playlists(input: &SearchPlaylistsInput) -> Option<String> {
    search(
        "playlist",
        &input.query,
        &input.market,
        input.limit,
        input.offset,
    )
}
pub(super) fn get_playlist(input: &GetPlaylistInput) -> Option<String> {
    Some(format!("/playlists/{}", id(&input.playlist_id)?))
}
pub(super) fn list_playlist_tracks(input: &ListPlaylistTracksInput) -> Option<String> {
    Some(target(
        format!("/playlists/{}/items", id(input.playlist_id.trim())?),
        page(&input.market, input.limit, input.offset, 50)?,
    ))
}
