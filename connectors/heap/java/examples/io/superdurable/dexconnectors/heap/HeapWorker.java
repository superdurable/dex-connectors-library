// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.projectconfig.*;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve all three Heap operations on the named heap connection. */
public final class HeapWorker {
    private HeapWorker() {}

    /** Start a Worker with the Heap environment app ID supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        HeapClient client =
                new HeapClient(
                        Objects.requireNonNull(
                                System.getenv("HEAP_APP_ID"), "HEAP_APP_ID is required"));
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new SetUserPropertiesFlow(client.setUserProperties()),
                                new SetAccountPropertiesFlow(client.setAccountProperties()),
                                new TrackEventFlow(client.trackEvent())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("heap-blobs").toString(),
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
