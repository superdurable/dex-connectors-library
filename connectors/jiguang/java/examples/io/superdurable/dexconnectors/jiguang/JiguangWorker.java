// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jiguang;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Arrays;
import java.util.Objects;

/** Serve the read-only Jiguang query on the named jiguang connection. */
public final class JiguangWorker {
    private JiguangWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        String origin = System.getenv().getOrDefault("JIGUANG_BASE_URL", "https://device.jpush.cn");
        String appKey =
                Objects.requireNonNull(
                        System.getenv("JIGUANG_APP_KEY"), "JIGUANG_APP_KEY is required");
        SecretString secret =
                new SecretString(
                        Objects.requireNonNull(
                                System.getenv("JIGUANG_MASTER_SECRET"),
                                "JIGUANG_MASTER_SECRET is required"));
        JiguangClient client = new JiguangClient(origin, call -> new Credentials(appKey, secret));
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new ListApplicationTagsFlow(client.listApplicationTags())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("jiguang-blobs").toString(),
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
