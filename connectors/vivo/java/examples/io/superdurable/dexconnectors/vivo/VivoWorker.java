// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.vivo;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve the read-only Vivo query on the named vivo connection. */
public final class VivoWorker {
    private VivoWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(VivoClient.fromProject(storage.load(), "vivo"));
        }
    }

    private static void serve(VivoClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Collections.<Flow<?>>singletonList(
                                new GetOnlineVersionFlow(client.getOnlineVersion())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("vivo-blobs").toString(),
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
