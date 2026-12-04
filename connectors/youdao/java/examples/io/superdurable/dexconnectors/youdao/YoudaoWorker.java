// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.youdao;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Collections;
import java.util.Map;
import java.util.Objects;

/** Serve the Youdao translation on the named youdao connection. */
public final class YoudaoWorker {
    private YoudaoWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        YoudaoClient client = clientFromEnvironment(System.getenv());
        Registry registry =
                new Registry(
                        Collections.<Flow<?>>singletonList(
                                new TranslateTextFlow(client.translateText())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("youdao-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static YoudaoClient clientFromEnvironment(Map<String, String> environment) {
        String endpoint = environment.getOrDefault("YOUDAO_BASE_URL", "");
        return new YoudaoClient(
                endpoint,
                call ->
                        new Credentials(
                                Objects.requireNonNull(
                                        environment.get("YOUDAO_APP_KEY"),
                                        "YOUDAO_APP_KEY is required"),
                                new SecretString(
                                        Objects.requireNonNull(
                                                environment.get("YOUDAO_APP_SECRET"),
                                                "YOUDAO_APP_SECRET is required"))));
    }
}
