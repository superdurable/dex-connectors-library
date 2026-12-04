// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wangdian;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.CredentialProvider;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Collections;
import java.util.Map;
import java.util.Objects;

/** Serve the Wangdian shop-list query on the named wangdian connection. */
public final class WangdianWorker {
    private WangdianWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        WangdianClient client = new WangdianClient(credentialsFromEnvironment(System.getenv()));
        Registry registry =
                new Registry(
                        Collections.<Flow<?>>singletonList(new ListShopsFlow(client.listShops())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("wangdian-blobs").toString(),
                                        16L << 20));
                Worker worker =
                        new Worker(
                                registry,
                                cache,
                                WorkerOptions.newBuilder().serverAddress(address).build())) {
            worker.start();
        }
    }

    static CredentialProvider<Credentials> credentialsFromEnvironment(
            Map<String, String> environment) {
        return call ->
                new Credentials(
                        new SecretString(
                                Objects.requireNonNull(
                                        environment.get("WANGDIAN_SID"),
                                        "WANGDIAN_SID is required")),
                        new SecretString(
                                Objects.requireNonNull(
                                        environment.get("WANGDIAN_APP_KEY"),
                                        "WANGDIAN_APP_KEY is required")),
                        new SecretString(
                                Objects.requireNonNull(
                                        environment.get("WANGDIAN_APP_SECRET"),
                                        "WANGDIAN_APP_SECRET is required")));
    }
}
