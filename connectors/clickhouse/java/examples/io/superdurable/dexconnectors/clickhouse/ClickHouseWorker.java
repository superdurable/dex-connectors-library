// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve all three ClickHouse queries on the named clickhouse connection. */
public final class ClickHouseWorker {
    private ClickHouseWorker() {}

    /** Start a Worker with the database connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String origin =
                Objects.requireNonNull(
                        System.getenv("CLICKHOUSE_BASE_URL"), "CLICKHOUSE_BASE_URL is required");
        String username =
                Objects.requireNonNull(
                        System.getenv("CLICKHOUSE_USERNAME"), "CLICKHOUSE_USERNAME is required");
        SecretString password =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("CLICKHOUSE_PASSWORD"),
                                "CLICKHOUSE_PASSWORD is required"));
        ClickHouseClient client =
                new ClickHouseClient(origin, call -> new Credentials(username, password));
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new ListDatabasesFlow(client.listDatabases()),
                                new ListTablesFlow(client.listTables()),
                                new ListColumnsFlow(client.listColumns())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("clickhouse-blobs").toString(),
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
