// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve the statement submission and cancellation Flows on the named Snowflake connection. */
public final class SnowflakeWorker {
    private SnowflakeWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(SnowflakeClient.fromProject(storage.load(), "snowflake"));
        }
    }

    private static void serve(SnowflakeClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Arrays.<Flow<?>>asList(
                                new SubmitStatementFlow(client.submitStatement()),
                                new GetStatementResultFlow(client.getStatementResult()),
                                new CancelStatementFlow(client.cancelStatement())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("snowflake-blobs").toString(),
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
