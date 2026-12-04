// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Objects;

/** Serve the Cainiao tracking query on the named cainiao connection. */
public final class WaybillWorker {
    private WaybillWorker() {}

    /** Start a Worker with the account credentials supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Credentials account =
                new Credentials(
                        Objects.requireNonNull(
                                System.getenv("CAINIAO_APP_KEY"), "CAINIAO_APP_KEY is required"),
                        new SecretString(
                                Objects.requireNonNull(
                                        System.getenv("CAINIAO_APP_SECRET"),
                                        "CAINIAO_APP_SECRET is required")),
                        new SecretString(
                                Objects.requireNonNull(
                                        System.getenv("CAINIAO_SESSION_KEY"),
                                        "CAINIAO_SESSION_KEY is required")));
        CainiaoClient client = new CainiaoClient(call -> account);
        Registry registry =
                new Registry(
                        java.util.Collections.<Flow<?>>singletonList(
                                new QueryWaybillTraceFlow(client.queryWaybillTrace())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("cainiao-blobs").toString(),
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
