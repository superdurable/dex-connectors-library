// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amap;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only Amap query on the named amap connection. */
public final class AmapWorker {
    private AmapWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String origin = System.getenv().getOrDefault("AMAP_BASE_URL", "https://restapi.amap.com");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("AMAP_API_KEY"), "AMAP_API_KEY is required"));
        AmapClient client = new AmapClient(origin, call -> key);
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(new GeocodeAddressFlow(client.geocodeAddress())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("amap-blobs").toString(),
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
