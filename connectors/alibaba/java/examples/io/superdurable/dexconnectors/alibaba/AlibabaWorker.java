// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alibaba;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Collections;
import java.util.Map;
import java.util.Objects;

/** Serve the Alibaba ecs-regions query on the named alibaba connection. */
public final class AlibabaWorker {
    private AlibabaWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        AlibabaClient client = clientFromEnvironment(System.getenv());
        Registry registry =
                new Registry(
                        Collections.<Flow<?>>singletonList(
                                new DescribeRegionsFlow(client.describeRegions())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("alibaba-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static AlibabaClient clientFromEnvironment(Map<String, String> environment) {
        String endpoint = environment.getOrDefault("ALIBABA_BASE_URL", "");
        return new AlibabaClient(
                endpoint,
                call ->
                        new Credentials(
                                new SecretString(
                                        Objects.requireNonNull(
                                                environment.get("ALIBABA_ACCESS_KEY_ID"),
                                                "ALIBABA_ACCESS_KEY_ID is required")),
                                new SecretString(
                                        Objects.requireNonNull(
                                                environment.get("ALIBABA_ACCESS_KEY_SECRET"),
                                                "ALIBABA_ACCESS_KEY_SECRET is required"))));
    }
}
