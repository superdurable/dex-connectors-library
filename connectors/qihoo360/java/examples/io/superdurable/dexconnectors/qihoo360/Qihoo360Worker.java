// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qihoo360;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only Qihoo360 query on the named qihoo360 connection. */
public final class Qihoo360Worker {
    private Qihoo360Worker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String model = System.getenv().getOrDefault("QIHOO360_MODEL", "360zhinao/360zhinao-pro");
        SecretString key =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("QIHOO360_API_KEY"), "QIHOO360_API_KEY is required"));
        Qihoo360Client client = new Qihoo360Client(model, call -> key);
        Registry registry =
                new Registry(Arrays.<Flow<?>>asList(new GenerateTextFlow(client.generateText())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("qihoo360-blobs").toString(),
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
