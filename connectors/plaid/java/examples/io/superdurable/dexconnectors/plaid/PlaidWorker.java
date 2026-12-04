// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;

/** Serve the account, Item inspection, and explicit offboarding Flows. */
public final class PlaidWorker {
    private PlaidWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(PlaidClient.fromProject(storage.load(), "plaid"));
        }
    }

    private static void serve(PlaidClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        java.util.Arrays.<Flow<?>>asList(
                                new GetAccountsFlow(client.getAccounts()),
                                new GetItemFlow(client.getItem()),
                                new RemoveItemFlow(client.removeItem())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("plaid-blobs").toString(),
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
