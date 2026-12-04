// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the read-only Coda queries on the named coda connection. */
public final class CodaWorker {
    private CodaWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(CodaClient.fromProject(storage.load(), "coda"));
        }
    }

    private static void serve(CodaClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new ListDocsFlow(client.listDocs()),
                                new GetDocFlow(client.getDoc()),
                                new ListTablesFlow(client.listTables()),
                                new GetTableFlow(client.getTable()),
                                new ListColumnsFlow(client.listColumns()),
                                new ListRowsFlow(client.listRows()),
                                new GetRowFlow(client.getRow())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("coda-blobs").toString(),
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
