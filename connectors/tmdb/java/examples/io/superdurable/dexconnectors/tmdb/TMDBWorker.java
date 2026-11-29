// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the six read-only TMDB queries on the named tmdb connection. */
public final class TMDBWorker {
    private TMDBWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(TMDBClient.fromProject(storage.load(), "tmdb"));
        }
    }

    private static void serve(TMDBClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new SearchMoviesFlow(client.searchMovies()),
                                new GetMovieFlow(client.getMovie()),
                                new SearchTVFlow(client.searchTV()),
                                new GetTVFlow(client.getTV()),
                                new SearchPeopleFlow(client.searchPeople()),
                                new GetPersonFlow(client.getPerson())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("tmdb-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }
}
