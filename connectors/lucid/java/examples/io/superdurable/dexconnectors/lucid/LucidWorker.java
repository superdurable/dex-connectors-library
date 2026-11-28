// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lucid;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Map;
import java.util.Objects;

/** Serve the Lucid document queries on the named lucid connection. */
public final class LucidWorker {
    private LucidWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        LucidClient client = clientFromEnvironment(System.getenv());
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new ListDocumentsFlow(client.listDocuments()),
                                new GetDocumentFlow(client.getDocument()),
                                new SearchDocumentsFlow(client.searchDocuments())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("lucid-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static LucidClient clientFromEnvironment(Map<String, String> environment) {
        String endpoint = environment.getOrDefault("LUCID_BASE_URL", "");
        return new LucidClient(
                endpoint,
                call ->
                        new SecretString(
                                Objects.requireNonNull(
                                        environment.get("LUCID_API_KEY"),
                                        "LUCID_API_KEY is required")));
    }
}
