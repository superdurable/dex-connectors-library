// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Objects;

/** Serve the TDengine metadata query on the named taosdata connection. */
public final class TDengineWorker {
    private TDengineWorker() {}

    /** Start a Worker with the database connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Credentials account =
                new Credentials(
                        requiredSecret("TDENGINE_CLOUD_URL"),
                        requiredSecret("TDENGINE_CLOUD_TOKEN"));
        TDengineClient client = new TDengineClient(call -> account);
        Registry registry =
                new Registry(
                        java.util.Collections.<Flow<?>>singletonList(
                                new ListDatabasesFlow(client.listDatabases())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("taosdata-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    private static SecretString requiredSecret(String name) {
        return new SecretString(Objects.requireNonNull(System.getenv(name), name + " is required"));
    }
}
