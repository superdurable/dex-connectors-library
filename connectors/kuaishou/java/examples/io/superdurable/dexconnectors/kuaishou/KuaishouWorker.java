// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve the read-only Kuaishou query on the named kuaishou connection. */
public final class KuaishouWorker {
    private KuaishouWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(KuaishouClient.fromProject(storage.load(), "kuaishou"));
        }
    }

    private static void serve(KuaishouClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Collections.<Flow<?>>singletonList(
                                new ListUserVideosFlow(client.listUserVideos())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("kuaishou-blobs").toString(),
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
