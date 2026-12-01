// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import io.superdurable.dex.BlobCache;
import io.superdurable.dex.BlobCacheConfig;
import io.superdurable.dex.Registry;
import io.superdurable.dex.Worker;
import io.superdurable.dex.WorkerOptions;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;
import java.nio.file.Files;
import java.util.Collections;

/** Run the refund lookup example on the configured Dex server. */
public final class LookupRefundWorker {
    private LookupRefundWorker() {}

    /** Start a Worker with the project's PostgreSQL connection. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            PostgreSqlClient connector = PostgreSqlClient.fromProject(storage.load(), LookupRefundFlow.CONNECTION_NAME);
            Registry registry = new Registry(Collections.singletonList(new LookupRefundFlow(connector.queryRows())));
            try (BlobCache cache = BlobCache.open(new BlobCacheConfig(
                        Files.createTempDirectory("postgresql-java-blobs").toString(), 16L << 20));
                    Worker worker = new Worker(registry, cache, WorkerOptions.newBuilder().serverAddress(address).build())) {
                worker.start();
            }
        }
    }
}
