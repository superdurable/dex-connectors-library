// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve all twelve Spotify Queries through the spotify-playlist-reader project connection. */
public final class SpotifyWorker {
    private SpotifyWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(SpotifyClient.fromProject(storage.load(), "spotify-playlist-reader"));
        }
    }

    private static void serve(SpotifyClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry = new Registry(flows(client));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("spotify-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static java.util.List<Flow<?>> flows(SpotifyClient client) {
        return java.util.Arrays.<Flow<?>>asList(
                new GetTrackFlow(client.getTrack()),
                new SearchTracksFlow(client.searchTracks()),
                new GetArtistFlow(client.getArtist()),
                new ListArtistAlbumsFlow(client.listArtistAlbums()),
                new SearchArtistsFlow(client.searchArtists()),
                new GetAlbumFlow(client.getAlbum()),
                new ListAlbumTracksFlow(client.listAlbumTracks()),
                new SearchAlbumsFlow(client.searchAlbums()),
                new ListUserPlaylistsFlow(client.listUserPlaylists()),
                new SearchPlaylistsFlow(client.searchPlaylists()),
                new GetPlaylistFlow(client.getPlaylist()),
                new ListPlaylistTracksFlow(client.listPlaylistTracks()));
    }
}
