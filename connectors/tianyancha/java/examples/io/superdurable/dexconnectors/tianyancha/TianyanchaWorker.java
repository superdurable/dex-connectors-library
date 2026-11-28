// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianyancha;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only Tianyancha query on the named tianyancha connection. */
public final class TianyanchaWorker {
    private TianyanchaWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("TIANYANCHA_API_KEY"),
                                "TIANYANCHA_API_KEY is required"));
        TianyanchaClient client = new TianyanchaClient(call -> key);
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetCompanyProfileFlow(client.getCompanyProfile())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("tianyancha-blobs").toString(),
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
