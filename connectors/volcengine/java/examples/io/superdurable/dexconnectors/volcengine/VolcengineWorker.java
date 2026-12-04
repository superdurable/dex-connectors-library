// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.volcengine;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Collections;
import java.util.Map;
import java.util.Objects;

/** Serve the Volcengine ecs-regions query on the named volcengine connection. */
public final class VolcengineWorker {
    private VolcengineWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        VolcengineClient client = clientFromEnvironment(System.getenv());
        Registry registry =
                new Registry(
                        Collections.<Flow<?>>singletonList(
                                new DescribeRegionsFlow(client.describeRegions())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("volcengine-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static VolcengineClient clientFromEnvironment(Map<String, String> environment) {
        String endpoint = environment.getOrDefault("VOLCENGINE_BASE_URL", "");
        return new VolcengineClient(
                endpoint,
                call ->
                        new Credentials(
                                new SecretString(
                                        Objects.requireNonNull(
                                                environment.get("VOLCENGINE_ACCESS_KEY_ID"),
                                                "VOLCENGINE_ACCESS_KEY_ID is required")),
                                new SecretString(
                                        Objects.requireNonNull(
                                                environment.get("VOLCENGINE_SECRET_ACCESS_KEY"),
                                                "VOLCENGINE_SECRET_ACCESS_KEY is required"))));
    }
}
