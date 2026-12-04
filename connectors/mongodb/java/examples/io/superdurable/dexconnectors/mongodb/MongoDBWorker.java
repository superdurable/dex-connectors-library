// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mongodb;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve both native MongoDB queries on the named mongodb connection. */
public final class MongoDBWorker {
    private MongoDBWorker() {}

    /** Start a Worker with the database connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String database =
                Objects.requireNonNull(
                        System.getenv("MONGODB_DATABASE"), "MONGODB_DATABASE is required");
        MongoDBClient client =
                new MongoDBClient(
                        database,
                        call ->
                                new SecretString(
                                        Objects.requireNonNull(
                                                System.getenv("MONGODB_CONNECTION_URI"),
                                                "MONGODB_CONNECTION_URI is required")));
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new FindDocumentsFlow(client.findDocuments()),
                                new AggregateDocumentsFlow(client.aggregateDocuments())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("mongodb-blobs").toString(),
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
