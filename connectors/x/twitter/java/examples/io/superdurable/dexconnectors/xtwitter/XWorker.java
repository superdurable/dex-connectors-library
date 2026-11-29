// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xtwitter;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Map;
import java.util.Objects;

/** Serve the read-only X queries on the named x-twitter connection. */
public final class XWorker {
    private XWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        XClient client = clientFromEnvironment(System.getenv());
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetUserFlow(client.getUser()),
                                new GetPostFlow(client.getPost()),
                                new SearchRecentPostsFlow(client.searchRecentPosts())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("x-twitter-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static XClient clientFromEnvironment(Map<String, String> environment) {
        return new XClient(
                environment.getOrDefault("X_BASE_URL", ""),
                call ->
                        new SecretString(
                                Objects.requireNonNull(
                                        environment.get("X_ACCESS_TOKEN"),
                                        "X_ACCESS_TOKEN is required")));
    }
}
