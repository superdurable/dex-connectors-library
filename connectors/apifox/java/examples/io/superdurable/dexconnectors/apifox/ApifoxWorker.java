// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.apifox;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only Apifox query on the named apifox connection. */
public final class ApifoxWorker {
    private ApifoxWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("APIFOX_ACCESS_TOKEN"),
                                "APIFOX_ACCESS_TOKEN is required"));
        ApifoxClient client = new ApifoxClient(call -> key);
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetProjectAPISummaryFlow(client.getProjectAPISummary())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("apifox-blobs").toString(),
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
