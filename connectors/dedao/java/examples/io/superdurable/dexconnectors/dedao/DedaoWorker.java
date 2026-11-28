// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.dedao;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only Dedao query on the named dedao connection. */
public final class DedaoWorker {
    private DedaoWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("DEDAO_API_KEY"), "DEDAO_API_KEY is required"));
        SecretString clientID =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("DEDAO_CLIENT_ID"), "DEDAO_CLIENT_ID is required"));
        DedaoClient client = new DedaoClient(call -> new Credentials(key, clientID));
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new GetNoteTaskStatusFlow(client.getNoteTaskStatus())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("dedao-blobs").toString(),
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
