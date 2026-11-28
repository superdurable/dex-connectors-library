// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kunlun;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only Mureka query on the named kunlun connection. */
public final class MurekaWorker {
    private MurekaWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("KUNLUN_API_KEY"), "KUNLUN_API_KEY is required"));
        MurekaClient client = new MurekaClient(call -> key);
        Registry registry =
                new Registry(Arrays.<Flow<?>>asList(new GetTaskStatusFlow(client.getTaskStatus())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("kunlun-blobs").toString(),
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
