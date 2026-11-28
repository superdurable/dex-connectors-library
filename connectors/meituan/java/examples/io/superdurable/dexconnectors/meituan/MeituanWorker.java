// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meituan;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Collections;
import java.util.Map;
import java.util.Objects;

/** Serve the Meituan order-status query on the named meituan connection. */
public final class MeituanWorker {
    private MeituanWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        MeituanClient client = clientFromEnvironment(System.getenv());
        Registry registry =
                new Registry(
                        Collections.<Flow<?>>singletonList(
                                new QueryOrderStatusFlow(client.queryOrderStatus())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("meituan-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static MeituanClient clientFromEnvironment(Map<String, String> environment) {
        String endpoint = environment.getOrDefault("MEITUAN_BASE_URL", "");
        return new MeituanClient(
                endpoint,
                call ->
                        new Credentials(
                                Objects.requireNonNull(
                                        environment.get("MEITUAN_APP_KEY"),
                                        "MEITUAN_APP_KEY is required"),
                                new SecretString(
                                        Objects.requireNonNull(
                                                environment.get("MEITUAN_SECRET"),
                                                "MEITUAN_SECRET is required"))));
    }
}
