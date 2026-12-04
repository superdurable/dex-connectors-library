// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.examples.HostedProjectStorage;

import java.nio.file.Files;
import java.util.Arrays;

/** Serve the six read-only Webflow queries on the named webflow connection. */
public final class WebflowWorker {
    private WebflowWorker() {}

    /** Start a Worker with the provider connection supplied through its environment. */
    public static void main(String[] args) throws Exception {
        try (HostedProjectStorage storage = HostedProjectStorage.open(System.getenv())) {
            serve(WebflowClient.fromProject(storage.load(), "webflow"));
        }
    }

    private static void serve(WebflowClient client) throws Exception {
        String address = System.getenv().getOrDefault("DEX_FLOW_SERVICE_ADDRESS", "127.0.0.1:8801");
        Registry registry =
                new Registry(
                        Arrays.<Flow<?>>asList(
                                new ListCollectionsFlow(client.listCollections()),
                                new GetCollectionFlow(client.getCollection()),
                                new ListCollectionItemsFlow(client.listCollectionItems()),
                                new GetCollectionItemFlow(client.getCollectionItem()),
                                new ListLiveCollectionItemsFlow(client.listLiveCollectionItems()),
                                new GetLiveCollectionItemFlow(client.getLiveCollectionItem())));
        try (BlobCache cache =
                        BlobCache.open(
                                new BlobCacheConfig(
                                        Files.createTempDirectory("webflow-blobs").toString(),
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
