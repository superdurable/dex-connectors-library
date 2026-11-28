// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only Instagram Business queries on the named instagram-business connection. */
public final class InstagramBusinessWorker {
    private InstagramBusinessWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("INSTAGRAM_USER_ACCESS_TOKEN"),
                                "INSTAGRAM_USER_ACCESS_TOKEN is required"));
        InstagramBusinessClient client = new InstagramBusinessClient(call -> key);
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetAccountFlow(client.getAccount()),
                                new GetMediaFlow(client.getMedia()),
                                new ListMediaFlow(client.listMedia())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("instagram-business-blobs")
                                                .toString(),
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
