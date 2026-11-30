// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/spotify/scenarios.json",
                "http://127.0.0.1:12345",
                "spotify",
                new HashSet<>(
                        Arrays.asList(
                                "getTrack",
                                "searchTracks",
                                "getArtist",
                                "listArtistAlbums",
                                "searchArtists",
                                "getAlbum",
                                "listAlbumTracks",
                                "searchAlbums",
                                "listUserPlaylists",
                                "searchPlaylists",
                                "getPlaylist",
                                "listPlaylistTracks")),
                "one-use-token",
                "",
                "");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> keys,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        SpotifyClient client =
                new SpotifyClient(
                        c ->
                                new SpotifyCredentials(
                                        "",
                                        new SecretString(""),
                                        keys.resolve(c),
                                        new SecretString("")),
                        "http://127.0.0.1:12345/v1",
                        transport,
                        limit);
        JsonNode input = scenario.required("input");
        switch (scenario.get("operation").asText()) {
            case "getTrack":
                return client.getTrack()
                        .invoke(call, SpotifyClient.JSON.treeToValue(input, GetTrackInput.class));
            case "searchTracks":
                return client.searchTracks()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(input, SearchTracksInput.class));
            case "getArtist":
                return client.getArtist()
                        .invoke(call, SpotifyClient.JSON.treeToValue(input, GetArtistInput.class));
            case "listArtistAlbums":
                return client.listArtistAlbums()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(input, ListArtistAlbumsInput.class));
            case "searchArtists":
                return client.searchArtists()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(input, SearchArtistsInput.class));
            case "getAlbum":
                return client.getAlbum()
                        .invoke(call, SpotifyClient.JSON.treeToValue(input, GetAlbumInput.class));
            case "listAlbumTracks":
                return client.listAlbumTracks()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(input, ListAlbumTracksInput.class));
            case "searchAlbums":
                return client.searchAlbums()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(input, SearchAlbumsInput.class));
            case "listUserPlaylists":
                return client.listUserPlaylists()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(
                                        input, ListUserPlaylistsInput.class));
            case "searchPlaylists":
                return client.searchPlaylists()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(input, SearchPlaylistsInput.class));
            case "getPlaylist":
                return client.getPlaylist()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(input, GetPlaylistInput.class));
            case "listPlaylistTracks":
                return client.listPlaylistTracks()
                        .invoke(
                                call,
                                SpotifyClient.JSON.treeToValue(
                                        input, ListPlaylistTracksInput.class));
            default:
                throw new AssertionError("Unknown Spotify query");
        }
    }
}
