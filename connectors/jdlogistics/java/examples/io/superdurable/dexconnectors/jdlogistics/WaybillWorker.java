// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Objects;

/** Serve the JDLogistics tracking query on the named jdlogistics connection. */
public final class WaybillWorker {
    private WaybillWorker() {}

    /** Start a Worker with the account credentials supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Credentials account =
                new Credentials(
                        Objects.requireNonNull(
                                System.getenv("JDLOGISTICS_APP_KEY"),
                                "JDLOGISTICS_APP_KEY is required"),
                        new SecretString(
                                Objects.requireNonNull(
                                        System.getenv("JDLOGISTICS_APP_SECRET"),
                                        "JDLOGISTICS_APP_SECRET is required")),
                        new SecretString(
                                Objects.requireNonNull(
                                        System.getenv("JDLOGISTICS_ACCESS_TOKEN"),
                                        "JDLOGISTICS_ACCESS_TOKEN is required")),
                        Objects.requireNonNull(
                                System.getenv("JDLOGISTICS_CUSTOMER_CODE"),
                                "JDLOGISTICS_CUSTOMER_CODE is required"));
        JDLogisticsClient client = new JDLogisticsClient(call -> account);
        Registry registry =
                new Registry(
                        java.util.Collections.<Flow<?>>singletonList(
                                new QueryWaybillTraceFlow(client.queryWaybillTrace())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("jdlogistics-blobs").toString(),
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
