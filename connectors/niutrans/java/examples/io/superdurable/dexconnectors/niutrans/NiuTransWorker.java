// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.niutrans;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Collections;
import java.util.Map;
import java.util.Objects;

/** Serve the NiuTrans translation on the named niutrans connection. */
public final class NiuTransWorker {
    private NiuTransWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        NiuTransClient client = clientFromEnvironment(System.getenv());
        Registry registry =
                new Registry(
                        Collections.<Flow<?>>singletonList(
                                new TranslateTextFlow(client.translateText())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("niutrans-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static NiuTransClient clientFromEnvironment(Map<String, String> environment) {
        String endpoint = environment.getOrDefault("NIUTRANS_BASE_URL", "");
        return new NiuTransClient(
                endpoint,
                call ->
                        new SecretString(
                                Objects.requireNonNull(
                                        environment.get("NIUTRANS_API_KEY"),
                                        "NIUTRANS_API_KEY is required")));
    }
}
