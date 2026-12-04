// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.SecretString;

import java.nio.file.Files;
import java.util.Objects;

/** Serve the Kuaidi100 tracking query on the named kuaidi100 connection. */
public final class WaybillWorker {
    private WaybillWorker() {}

    /** Start a Worker with the account credentials supplied through its environment. */
    public static void main(String[] args) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Credentials account =
                new Credentials(
                        new SecretString(
                                Objects.requireNonNull(
                                        System.getenv("KUAIDI100_CUSTOMER"),
                                        "KUAIDI100_CUSTOMER is required")),
                        new SecretString(
                                Objects.requireNonNull(
                                        System.getenv("KUAIDI100_KEY"),
                                        "KUAIDI100_KEY is required")));
        Kuaidi100Client client = new Kuaidi100Client(call -> account);
        Registry registry =
                new Registry(
                        java.util.Collections.<Flow<?>>singletonList(
                                new QueryTrackingFlow(client.queryTracking())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("kuaidi100-blobs").toString(),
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
