// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingpp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only PingPP query on the named pingpp connection. */
public final class PingPPWorker {
    private PingPPWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String origin = System.getenv().getOrDefault("PINGPP_BASE_URL", "https://api.pingxx.com");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("PINGPP_API_KEY"), "PINGPP_API_KEY is required"));
        PingPPClient client = new PingPPClient(origin, call -> key);
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(new GetChargeStatusFlow(client.getChargeStatus())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("pingpp-blobs").toString(),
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
