// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_spotify::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("spotify", "http://127.0.0.1:12345", |scenario| {
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            Credentials {
                client_id: String::new(),
                client_secret: SecretString::new(""),
                refresh_token: SecretString::new(""),
                access_token: SecretString::new("one-use-token"),
            },
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "http://127.0.0.1:12345/v1",
                4 << 20,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getTrack" => scenario.check(client.get_track()),
            "searchTracks" => scenario.check(client.search_tracks()),
            "getArtist" => scenario.check(client.get_artist()),
            "listArtistAlbums" => scenario.check(client.list_artist_albums()),
            "searchArtists" => scenario.check(client.search_artists()),
            "getAlbum" => scenario.check(client.get_album()),
            "listAlbumTracks" => scenario.check(client.list_album_tracks()),
            "searchAlbums" => scenario.check(client.search_albums()),
            "listUserPlaylists" => scenario.check(client.list_user_playlists()),
            "searchPlaylists" => scenario.check(client.search_playlists()),
            "getPlaylist" => scenario.check(client.get_playlist()),
            "listPlaylistTracks" => scenario.check(client.list_playlist_tracks()),
            operation => panic!("Unexpected operation {operation} in {}", scenario.name),
        }
    });
}
